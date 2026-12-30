#!/usr/bin/env python3
"""EIGHT WAYS ON A VGA: THE WHALE'S SPOUT (FLIPPER-SPEC 126.11). Throws staged on both sides off a disk (build/eightvga360.img, or $FF_BUILD's; only read), and what is said of them is read off
the finished picture of every refresh; each is played once more with no spout drawn.

    python3 tests/flipper/ffspout.py [--throws 4] [--side both|left|right] [--shift] [--stops] [--late N] [--run N] [--gaps N] [--machine os8088_xt_vga_sb_pvga1a] [--shots DIR] [--why]
    --shift   a Shift every quarter of a second or so, whatever the ball does      --stops   the game paused, help opened, the ball lost at once, a throw each; and the game left for the window and begun again

What makes it fail:
  the gap     a line with no water between the ball and the column's foot for two refreshes in a row; or for one, in more than --gaps refreshes a throw (.5; with --shift 3): an image that came
              late has its new rows behind the beam
  aside       going up, the ball is more than 7 pixels beside the way the water has
  broken      let go, the column is not one piece for two refreshes in a row (for one the beam may meet its foot at work), or is not gone in 1.4 s (with --shift 2.2)
  in parts    the pelican, his eyes, his skin or a gull shows part of one picture and part of another
  the flipper where the column passes behind one, its pixels are its pose's, whatever stands behind; and under the column's foot the plate round it is the plate: not so for three refreshes in a row
  the plate   video memory afterwards, everybody at rest, is not as it is without a spout, wherever a column can stand (a flipper may be in another pose, whole)
  late        more late images than without a spout, over --late a throw (3; with --shift 9), or more than --run in a row (4; with --shift 8)
Exit 1 when one of them does.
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
        self.mid, self.up = {}, {"left": SP.SIDES[0][0], "right": SP.SIDES[1][0]}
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
        self.plate, self.poses = plate, [[*poses[n], plate] for n, _ in S.FINS]
        base = (np.frombuffer(G.a["pal"].tobytes(), np.uint8).reshape(-1, 3) >> 2).astype(np.int32)
        self.still = np.where(G.idx[..., None] < 48, base[G.idx], -1)

    def ghosts(self, s, side, over):
        """{(flipper, its pose, line)} that is not as it should be, of the two that the column passes behind."""
        np, g, out = self.np, s.g, set()
        up, b = self.up[side], g.word(g.vat("sp_b"))
        for f in (2, 4) if side == "left" else (3, 5):
            k = s.m.read(g.vat("ffv_shown") + f, 1)[0]
            if k > 3:
                continue
            rows = np.nonzero(np.any([v[:, up - 8:up + 8] != self.plate[:, up - 8:up + 8] for v in self.poses[f][:3]], (0, 2)))[0]
            y0, y1 = int(rows[0]), int(rows[-1]) + 1
            a = np.frombuffer(b"".join(bytes(q) for q in s.m.planes(80 * y0, 80 * (y1 - y0))), np.uint8).reshape(4, -1).T.reshape(y1 - y0, 320)
            want = self.poses[f][k][y0:y1]
            bad = (a != want) & ((want != self.plate[y0:y1]) | (np.arange(y0, y1)[:, None] >= b))
            bad[:, :up - 8] = bad[:, up + 8:] = False
            for x, y, x1, y2 in over:
                bad[max(0, y - y0):max(0, y2 - y0), max(0, x):max(0, x1)] = False
            out |= {(f, k, y0 + int(y)) for y in np.nonzero(bad.any(1))[0]}
        return out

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


FALLS = (128, 203, 161, 145, 180)                                       # (where in the pit it falls, a throw: the whale has it from 124 to 207)


def stage(s, got, rnd, x=161):
    """The ball by the pit's mouth, at x, and the whale ready to have it, and the table at rest."""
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
    s.ball(x * 256, 555 * 307, 0, 300)


def loose(s):
    """[(picture, x, line)] of who swims, and the like."""
    return [struct.unpack_from("<Hhh", z, 10) for z in [s.m.read(s.g.vat("ffv_ls") + 16 * i, 16) for i in range(len(s.S.SC.SLOTS) - 2)] if z[8]]


def rest(s, n):
    for _ in range(n):
        s.ball(160 * 256, 560 * 307)
        s.look()


def glass(s, cam=None):
    """Video memory: the table, or the view at line `cam`."""
    np = s.G.np
    at, n = (0, 640) if cam is None else (cam, 200)
    return np.frombuffer(b"".join(bytes(q) for q in s.m.planes(80 * at, 80 * n)), np.uint8).reshape(4, -1).T.reshape(n, 320)


def press(s, key, frames=4):
    s.m.key(key, down=True, up=False)
    s.m.advance(frames=frames)
    s.m.key(key, down=False, up=True)
    s.m.advance(frames=6)


def stop(s, what):
    """What may come between: the game paused, help opened and closed, the ball lost at once."""
    m, g = s.m, s.g
    if what == "lost":
        s.w("safe_t", 0), s.w("extra", 0), s.ball(40 * 256, 94600)
        return
    press(s, dict(pause="KeyP", help="KeyH")[what])
    t = g.word(g.eat("ffs_t"))
    m.advance(frames=80)
    stood = g.word(g.eat("ffs_t")) - t < 8
    assert stood or what == "help", "a pause: the game goes on"
    s.stood.append((what, stood))                          # (help says no while there is no time for its page)
    if stood:
        press(s, dict(pause="KeyP", help="KeyH")[what])
    m.advance(frames=20)
    s.c = m.advance(frames=1)["cycles"]


STOPS = (("pause", 10), ("pause", 40), ("pause", -8)), (("help", 14), ("help", 60), ("help", -5)), (("lost", -4),), (("help", 85), ("pause", -20), ("lost", -30))      # (at which refresh; under 0: so many after the ball is let go)


def leave(job):
    """THE GAME LEFT FOR THE WINDOW with the column up, and begun again: [(when, the pixels that are not as they were)]."""
    side, machine, mask = job
    import os88marty as M
    import ffscene
    s, out = ffscene.Stage(machine), []
    m, g = s.m, s.g
    np = s.G.np
    try:
        for when in (25, 70, -10):
            stage(s, FINS[side][0], random.Random(3))
            n, let = 0, None
            while g.word(g.eat("ffs_state")) != 2:
                s.look()
            while (let is None or n < let - when) if when < 0 else n < when:
                s.look()
                n += 1
                if let is None and g.word(g.eat("ffs_state")) != 2:
                    let = n
            assert m.read(g.vat("sp_up"), 1)[0], "no column stands"
            m.run(), m.key("Escape")
            M.guest_sleep(m, 9)
            g.rebase()
            m.bp_exec(g.at("..@ff_t_loaded"))
            m.run(), m.key("Enter")
            assert m.wait_stop(300) == "breakpoint", "the game does not begin again"
            g.ebase, g.vbase = g.word(g.at("ff_eds")) << 4, g.word(g.at("ff_vds")) << 4
            m.bp_exec()
            m.pause()
            for _ in range(60):
                m.advance(cycles=HZ // 3, exact=True)
                if not m.read(g.eat("ffe_attr"), 1)[0]:
                    break
                m.key("Enter")
            s.throw()
            rest(s, 60)
            d = np.isin(glass(s), (191, 254, 255)) & mask
            out.append((when, int(d.sum())))
    finally:
        s.rig.close()
    return out


def play(job):
    side, n, shift, machine, shots, spout, stops = job
    import ffscene
    import os88marty as M
    s = ffscene.Stage(machine)
    m, g, G = s.m, s.g, s.G
    L, np, S = Look(G), G.np, G.S
    s.stood = []
    rnd, out = random.Random(7), []
    try:
        if not spout:
            m.write(g.eat("ffov_spout"), b"\xc3")
        for t in range(n):
            for _ in range(3):                             # (the ball may miss the pit: it is thrown again)
                stage(s, FINS[side][t % 5], rnd, FALLS[t % 5])
                for _ in range(400):
                    if g.word(g.eat("ffs_state")) == 2:
                        break
                    s.look()
                else:
                    continue
                break
            else:
                raise SystemExit("ffspout: throw %d on the %s: no spout" % (t, side))
            miss = lambda: g.word(g.eat("ffe_miss"))      # noqa: E731
            r = dict(side=side, aside=[], ghosts=[], gone=0, away=[], gaps=[], broken=[], parts=[], none=0, looks=0, late=0, after=0, foot=[])
            m0, let, c0, nxt, down = miss(), None, s.c, .15, False
            frames, lates = (lambda: g.word(g.eat("ffe_frames"))), [(0, miss())]      # noqa: E731
            box, at, now, overs, ghost = None, None, None, [], []
            while let is None or s.c - let < (WATCH + .8 * shift) * HZ:
                if shift and (s.c - c0) / HZ >= nxt:
                    down = not down
                    nxt = (s.c - c0) / HZ + (rnd.uniform(.08, .16) if down else rnd.uniform(.15, .4))
                    s.rig.hold({rnd.choice(["ShiftLeft", "ShiftRight"])} if down else set())
                ball = box
                due = [w for w, k in STOPS[t % 4] if k == (r["looks"] if let is None else -(r["looks"] - at0))] if stops else []
                if due:
                    t0 = s.c
                    stop(s, due[0])
                    if let is not None:                    # (its foot stood as well)
                        let += s.c - t0
                cam = s.look()
                q = struct.unpack("<4H", m.read(g.vat("ffv_o"), 8))      # (the module's word for the ball: on the picture that is finished next)
                k = g.word(g.vat("ffv_nfr")) - S.A["FFB_BLUR0"]
                at, now = now, q
                box = q[1] + q[3] - (L.low[k] if 0 <= k < 24 else 0)       # the line under its last
                r["looks"] += 1
                if miss() != lates[-1][1]:
                    lates.append((frames(), miss()))
                state = g.word(g.eat("ffs_state"))
                if state != 2 and let is None:
                    let, r["late"] = s.c, miss() - m0
                    m0, at0 = miss(), r["looks"]
                if shots:
                    M.write_png_rgb("%s/spout-%s-%d-%03d.png" % (shots, side, t, r["looks"]), *m.fbuf())
                if cam is None:
                    continue
                overs = (overs + [s.over + [(q[1] - 36, q[2] - 36, q[1] + 36, q[2] + 36) for q in loose(s)]])[-6:]       # (the glass is an image or two behind the engine's words)
                over = [q for v in overs for q in v] + [(L.up[side] - 22, 0, L.up[side] + 22, 640)] * spout
                for who in ("pelican", "eyes"):
                    st = G.state(who, cam, over)[0]
                    if st is not None and not st:
                        r["parts"].append((r["looks"], cam, who))
                for a, b, who in (("birds", "birds2", "gulls"), ("skin", "skin2", "skin")):
                    a, b = G.state(a, cam, over, .9)[0], G.state(b, cam, over, .9)[0]
                    if a is not None and b is not None and not (a and b if who == "gulls" else a & b):
                        r["parts"].append((r["looks"], cam, who))
                if let is None and state == 2:
                    y = min(g.word(g.eat("ffe_bcy")), 617)
                    x = next(x0 + (x1 - x0) * (y0 - y) / ((y0 - y1) or 1) for (x0, y0), (x1, y1) in zip(L.ways[side], L.ways[side][1:] + [(L.ways[side][-1][0], -99)]) if y0 >= y >= y1)
                    if abs(g.word(g.eat("ffe_bcx")) - x) > 7:
                        r["aside"].append((r["looks"], y, g.word(g.eat("ffe_bcx")), round(x)))
                if let is None and r["looks"] > 4 and at:
                    if abs(L.ball(at, cam)) > 4:
                        r["away"].append((r["looks"], cam, at[1]))      # (an image that came late: the view has gone on and the ball has not. It is so without a spout)
                        continue
                if not spout:
                    continue
                ghost = (ghost + [L.ghosts(s, side, [q for v in overs for q in v]) if m.read(g.vat("sp_up"), 1)[0] else set()])[-3:]
                if len(ghost) == 3 and set.intersection(*ghost):
                    r["ghosts"].append((r["looks"], sorted(set.intersection(*ghost))[:3]))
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
                    if not m.read(g.vat("sp_up"), 1)[0] and not r["gone"]:
                        r["gone"] = round((s.c - let) / HZ, 2)
                    if s.balls[-1]:                        # (nor is what the ball is over a break)
                        for i in range(max(0, s.balls[-1][1] - cam - 24), min(len(w), s.balls[-1][1] - cam + 25)):
                            w[i] = True
                    k = [q for q in runs(w) if q[1] - q[0] > 2 and any(v[i] for i in range(q[0], q[1] + 1))]
                    if len(k) > 1:
                        r["broken"].append((r["looks"], cam, [(a + cam, b + cam) for a, b in k]))
                    if k and s.c - let > (2.2 if shift else 1.4) * HZ:
                        r["broken"].append((r["looks"], cam, "stands yet"))
            r["after"] = miss() - m0
            r["run"], k = 0, 0
            for (f0, _), (f1, _) in zip(lates, lates[1:]):
                k = k + 1 if f1 - f0 == 1 else 1
                r["run"] = max(r["run"], k)
            s.rig.hold(set())
            for _ in range(200):                           # (till it is played out, and everybody is where he was)
                s.w("state", 0)
                if not m.read(g.eat("ffov_jet"), 1)[0]:
                    break
                rest(s, 1)
            rest(s, 150)
            r["vram"] = glass(s).copy()
            r["loose"] = loose(s)
            r["stood"], s.stood = s.stood, []
            out.append(r)
    finally:
        s.rig.close()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--throws", type=int, default=4)
    ap.add_argument("--side", default="both", choices=("both", "left", "right"))
    ap.add_argument("--shift", action="store_true")
    ap.add_argument("--late", type=float)
    ap.add_argument("--run", type=int)
    ap.add_argument("--gaps", type=float)
    ap.add_argument("--machine", default="os8088_xt_vga_sb_pvga1a")
    ap.add_argument("--shots")
    ap.add_argument("--stops", action="store_true", help="the game paused, help opened, the ball lost at once: four throws a side; and the game left and begun again")
    ap.add_argument("--why", action="store_true")
    a = ap.parse_args()
    for k, v, w in (("late", 3, 9), ("run", 4, 8), ("gaps", .5, 3)):
        if getattr(a, k) is None:
            setattr(a, k, w if a.shift else v)
    if a.stops:
        a.throws = max(a.throws, 4)
    sides = ("left", "right") if a.side == "both" else (a.side,)
    jobs = [(s, a.throws, a.shift, a.machine, a.shots if sp else None, sp, a.stops) for sp in (True, False) for s in sides]
    with mp.Pool(min(len(jobs), 3)) as p:
        rs = p.map(play, jobs, chunksize=1)
    import numpy as np
    import ffscene  # noqa: F401
    import ffspout as SP
    import ffsurf as S
    S.describe()
    way = S.model()[0].ways(140)
    bad, masks = 0, {}
    plate, poses = S.picture()
    boxes = []
    for n, _ in S.FINS:
        y, x = np.nonzero(np.any([v != plate for v in poses[n]], 0))
        boxes.append((y.min(), y.max() + 1, x.min(), x.max() + 1, list(poses[n]) + [plate]))
    for i, side in enumerate(sides):
        r, plain = rs[i], rs[i + len(sides)]
        b = SP.band([(161, 618)] + [(x / 64, y / 64 / 1.2) for _, x, y, _ in way[S.A["FFOP_SPOUT" + side[0].upper()]]], side == "right")
        mask = np.zeros((640, 320), bool)
        for y, (x0, x1) in b.items():
            mask[max(0, y - 12):y + 24, max(0, x0 - 8):x1 + 9] = True
        masks[side] = mask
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
        n = len(r)
        late, after, were = sum(q["late"] for q in r), sum(q["after"] for q in r), sum(q["late"] + q["after"] for q in plain)
        ghosts = sum(len(q["ghosts"]) for q in r)
        run, parts = max(q["run"] for q in r), sum(len(q["parts"]) for q in r)
        two = sum(v[0] - u[0] == 1 for q in r for u, v in zip(q["gaps"], q["gaps"][1:]))
        aside = sum(len(q["aside"]) for q in r)
        fail = [k for k, v in (("aside", aside), ("the gap", gaps > a.gaps * n or two), ("broken", sum(v[0] - u[0] == 1 for q in r for u, v in zip(q["broken"], q["broken"][1:]))), ("in parts", parts), ("the flipper", ghosts), ("the plate", any(off)), ("late", late + after > were + a.late * n or run > a.run)) if v]
        bad += bool(fail)
        print("%-5s %d throws, %d refreshes: the ball beside the water in %d of them, a gap in %d%s, broken in %d, somebody in parts in %d (without it %d), a flipper or what is round it wrong in %d; pixels of the plate that are not as without it: %s; late images %d going up "
              "and %d after, %d in a row at most (without it %d and %d)%s" % (side, n, sum(q["looks"] for q in r), aside, gaps, ", %d two in a row" % two if two else "", broken, parts, sum(len(q["parts"]) for q in plain), ghosts, off, late, after,
                                                                         run, sum(q["late"] for q in plain), sum(q["after"] for q in plain), "   FAIL: " + ", ".join(fail) if fail else ""))
        if a.why:
            for q in r:
                print("     %sgone after %.2f s; gaps %s broken %s parts %s, flippers %s; the ball an image behind the view (that is so without a spout) %s" % ("%s; " % q["stood"] if q["stood"] else "", q["gone"], q["gaps"][:12], q["broken"][:6], q["parts"][:6], q["ghosts"][:6], q["away"][:9]))
    if a.stops:
        with mp.Pool(2) as p:
            for side, r in zip(sides, p.map(leave, [(s, a.machine, masks[s]) for s in sides])):
                print("%-5s the game left with the column up, and begun again: water on the plate %s%s" % (side, r, "   FAIL" if any(v for _, v in r) else ""))
                bad += any(v for _, v in r)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
