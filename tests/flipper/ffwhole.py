#!/usr/bin/env python3
"""EIGHT WAYS ON A VGA: IS EVERYBODY WHOLE, AND HOW SOON (FLIPPER-SPEC 126.6)? A game played, and what is said of it is read off the finished picture of every refresh, not off what the game means to show.

    python3 tests/flipper/ffwhole.py [--busy] [--secs 40] [--seed 1,2] [--machine os8088_xt_vga_sb_pvga1a] [--both] [--shots]
    --busy    over ffplay.py's player a Shift every third of a second or so, whatever the ball does
    --both    the two of them, side by side
    --floats  the ball lies on the water: it is put back in the middle of the surface whenever the current has it near an edge, and smacked under now and then

Told, of the shipped disk (build/eightvga360.img), which is only read:
  how soon    from the step in which the ball meets somebody, or the key goes down, to the first finished picture with the whole of what answers it: ms, the middle one and the worst
  parts       refreshes in which a gull, the pelican, his eyes, his skin or his mouth is in the view and shows part of one picture and part of another. NONE MAY
  late        images that stood longer than their two refreshes, of a hundred; the model's clock over the real one, and its worst second
  the display how long at the most a page stood there with some of its rows not sent
  the words   how often, and for how long, the display in the view was parts of two pages
  the diver   images in which the model has him in the view and the glass has not got him; how far behind he is, and the longest he stood while he should have moved
Exit 1 when anybody is seen in parts.
"""
import argparse
import json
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
#        what happens, whose answer it is, what of him has to be there
WANT = {"PELICAN": [("pelican", {(1, 2)}), ("mouth", {1})], "GULL": [("mouth", {2}), ("eyes", {"open"}), ("feathers", {1})], "BOY": [("mouth", {1}), ("eyes", {"open"})], "LAUNCH": [("mouth", {1}), ("pelican", {(0, 2)})],
        "SPLASH": [("splash", {1})], "FIN": [("mouth", {1}), ("skin", {"blush"})], "LOST": [("mouth", {3}), ("eyes", {"shock"}), ("skin", {"white"})], "GONDOLA": [("mouth", {1})], "DUNK": [("mouth", {5}), ("eyes", {"shut"})]}
FACES = {k: v for k, v in zip("GULL PELICAN BOY LAUNCH SCOOP TOSS GONDOLA DIVER BOOM BOAT MORAY PUSH DUNK FIN RIDE JACKPOT SPOUT GOLD PEARL LOST FLAT SPLAT CLEAN STIR".split(),
                              "2o 1o 1o 1o 2o 2o 1o 1o 4h 4h 4h 4o 5s 1h 2o 2o 2o 2o 2o 3x 3x 4h 1o 4h".split())}               # ffocv.inc ffov_faces: a mouth and a lid
WITHIN = 1.2                                               # (seconds an answer may take before it is said to have none: something else happened to him)


class Busy:
    """The keys of ffplay.py's bot, and over them a Shift every third of a second or so, held a tenth to a third."""

    def __init__(self, seed):
        self.r, self.next, self.till = random.Random("busy %d" % seed), 0.0, {}

    def keys(self, t, play):
        r = self.r
        if play and t > self.next:
            self.next = t + r.uniform(.15, .6)
            self.till[r.choice(["ShiftLeft", "ShiftRight"])] = t + r.uniform(.07, .3)
            if r.random() < .2:
                self.till["ShiftLeft"] = self.till["ShiftRight"] = t + r.uniform(.07, .3)
        return {k for k, v in self.till.items() if v > t}


class Glass:
    """The finished picture, asked who is in it and how."""

    def __init__(self):
        import numpy as np
        import ffsurf
        self.np, self.S = np, ffsurf
        ffsurf.describe()
        a = self.a = ffsurf.art_()
        self.idx = ffsurf.picture()[0]
        r = ffsurf.runs_by_name()
        six = lambda b: (np.frombuffer(bytes(b), np.uint8).reshape(-1, 3) >> 2).astype(np.int32)     # noqa: E731
        self.at = {n: (r[n]["start"], r[n]["n"]) for n in ("birds", "birds2", "pelican", "eyes", "skin", "skin2")}
        self.sets = {}
        for n in self.at:                                  # every picture of a group, in every look
            v = []
            for k, look in enumerate(ffsurf.LOOKS[:3]):
                v += [(k, i, six(f)) for i, f in enumerate(ffsurf.frames(n, look))]
            v += [(3, i, six(f)) for i, f in enumerate(ffsurf.behind(n))] if n in ("skin", "skin2", "eyes") else []
            self.sets[n] = v
        self.px = {}
        for n, (at, k) in self.at.items():
            mx, my = 132, 276                              # (none in his mouth's box or in that of what a gull lets go: they are drawn over)
            free = np.ones(self.idx.shape, bool)
            free[my:my + 17, mx:mx + 56] = free[211:246, 144:176] = False
            free &= ~np.repeat(ffsurf.used(), 4, 1)        # (...nor what is a flipper's)
            if at >= 192:                                  # (an end's: the top's)
                free[200:] = False
            self.px[n] = [np.argwhere((self.idx == at + e) & free) for e in range(k)]
        self.places = [np.argwhere((self.idx >= self.at["birds"][0]) & (self.idx < self.at["birds"][0] + 28) & self.near(x, y)) for x, y in a["places"]]
        mouths, _ = ffsurf.stand()
        x, y = ffsurf._P["mouth"]
        m = np.stack(mouths)
        self.mpix = np.argwhere(m[0] != ffsurf.SC.HOLE) + (y, x)
        self.mval = m[:, m[0] != ffsurf.SC.HOLE]
        base = np.concatenate([(np.frombuffer(a["pal"].tobytes(), np.uint8).reshape(-1, 3) >> 2)[:48]]).astype(np.int32)
        self.art = {0: base, **{k: six(ffsurf.look_pal(look))[:48] for k, look in enumerate(ffsurf.LOOKS[:3])}}
        still = np.argwhere((self.idx < 24) & (np.arange(640)[:, None] % 7 == 3) & (np.arange(320) % 5 == 2))
        self.still = still
        self.lastcam, self.swim = 0, {}

    def near(self, x, y):
        np = self.np
        return (abs(np.arange(640)[:, None] - y) <= 8) & (abs(np.arange(320)[None] - x) <= 15)

    def look(self, m, cams):
        """-> {who: what he shows, None for part of two}, only of those who are in the view with nothing over them."""
        np = self.np
        w, h, rgb = m.fbuf()
        o = np.frombuffer(bytes(rgb), np.uint8).reshape(h, w, 3)[::2, ::2][:200, :320].astype(np.int32) >> 2
        self.o = o

        def fits(cam):
            p = self.still[(self.still[:, 0] >= cam) & (self.still[:, 0] < cam + 200)]
            got, idx = o[p[:, 0] - cam, p[:, 1]], self.idx[p[:, 0], p[:, 1]]
            return max(((got == self.art[k][idx]).all(1).mean(), k) for k in (0, 1, 2))
        best = max((fits(c) + (c,) for c in dict.fromkeys(cams)), key=lambda v: v[0])
        self.fit, self.k, cam = best
        self.cam = cam
        if best[0] < .8:
            return None
        return cam

    def swims(self, at, cam, over):
        """Whether the picture `at` (number, x, line) of a loose thing is on the glass: of its pixels in the view with no ball by them, nearly all; None: too few to say."""
        np = self.np
        if at[0] not in self.swim:
            p = self.S.SC.drawn(at[0], self.a["sprites"], self.a["pal"])
            q = np.argwhere(p < 48)
            self.swim[at[0]] = q, p[q[:, 0], q[:, 1]], self.S.SC.pictures(self.a["sprites"], self.a["pal"])[at[0]][1:]
        q, v, (hx, hy) = self.swim[at[0]]
        y, x = q[:, 0] + at[2] - hy, q[:, 1] + (at[1] - hx + 2 & ~3)      # (it stands on the nearest whole address)
        k = (y >= cam + 1) & (y < cam + 199) & (x >= 0) & (x < 320)
        for x0, y0, x1, y1 in over:
            k &= ~((x >= x0) & (x < x1) & (y >= y0) & (y < y1))
        if k.sum() < .4 * len(v):
            return None
        return bool((self.o[y[k] - cam, x[k]] == self.art[self.k][v[k]]).all(1).mean() > .9)

    def clear(self, pix, cam, over):
        """The pixels of a thing that are in the view and have no ball or loose thing on them; None: too few to say."""
        np = self.np
        v = (pix[:, 0] >= cam + 1) & (pix[:, 0] < cam + 199)
        for x0, y0, x1, y1 in over:
            v &= ~((pix[:, 1] >= x0) & (pix[:, 1] < x1) & (pix[:, 0] >= y0) & (pix[:, 0] < y1))
        return pix[v]

    def state(self, n, cam, over, least=.6):
        """Group n: the set of its pictures that the glass has, by every entry of it that can be seen; None: too little of him; an empty set: part of two."""
        np = self.np
        cols, known = [], []
        for e, p in enumerate(self.px[n]):
            if n.startswith("birds"):
                p = self.clear(p, cam, over)
            else:
                p = self.clear(p, cam, over)
            if len(p):
                c = self.o[p[:, 0] - cam, p[:, 1]]
                cols.append(c[0] if (c == c[0]).all() else np.array([-1, -1, -1]))
                known.append(e)
        if len(known) < least * len(self.px[n]):
            return None, None
        cols, known = np.array(cols), np.array(known)
        out = {(k, i) for k, i, f in self.sets[n] if (f[known] == cols).all()}
        return out, (known, cols)


class Words:
    """THE DISPLAY IN THE VIEW IS ONE PAGE OR IT IS PARTS OF TWO: its dots on the glass against every canvas the module has had of late. Which colour a level is, is not asked:
    in a page that is whole each level is one colour."""

    def __init__(self, G, m, g, displays):
        self.G, self.m, self.g, self.at, self.disp, self.had, self.runs, self.k, self.looks = G, m, g, None, displays, [], [], 0, 0

    def look(self, cam, over, clip):
        if self.at is None:                        # (what is shown while no clip is: the words' layer)
            if clip:
                return
            self.at = self.g.vbase + self.g.word(self.g.vat("fd_src"))
        np, b = self.G.np, self.m.read(self.at, 384)
        if not self.had or self.had[-1][0] != b:
            q = np.frombuffer(b, np.uint8).reshape(24, 16)
            self.had = (self.had + [(b, (q[:, :, None] >> np.array([6, 4, 2, 0]) & 3).reshape(24, 64))])[-400:]
        d = next(((x, y) for x, y in self.disp if cam is not None and cam <= y and y + 48 <= cam + 200), None)
        if d is None or clip or any(x0 < d[0] + 128 and x1 > d[0] and y0 < d[1] + 48 and y1 > d[1] for x0, y0, x1, y1 in over):
            return self.end()
        o = self.G.o[d[1] - cam:d[1] - cam + 48:2, d[0]:d[0] + 128:2].astype(np.int64)
        o = o[..., 0] << 16 | o[..., 1] << 8 | o[..., 2]
        self.looks += 1
        for _, q in reversed(self.had):
            if all(len(np.unique(o[q == v])) <= 1 for v in range(4)) and len({int(o[q == v][0]) for v in range(4) if (q == v).any()}) == len(np.unique(q)):
                return self.end()
        if self.m.read(self.g.vat("fd_nd"), 1)[0] == 24:   # (every row owed, so none of it is new: a clip's last picture, which no canvas had)
            return self.end()
        self.k += 1
        if os.environ.get("FF_WORDS"):
            best = max(range(len(self.had)), key=lambda i: sum(all(len(np.unique(o[r][self.had[i][1][r] == v])) <= 1 for v in range(4)) for r in range(24)))
            n = lambda w: self.m.read(self.g.vat(w), 1)[0]                          # noqa: E731
            print("     parts, look %d of it: cam %d, display %d (pointed at %d), owes %d, the other %d, age %d; the engine: dwait %d, half %d, pend %d; pages %d, of the best %d back" % (
                self.k, cam, d[1], n("ffv_dcur"), n("fd_nd"), n("fd_nd2"), n("ffv_dcage") if "ffv_dcage" in self.g.v else -1, *(self.m.read(self.g.eat(w), 1)[0] for w in ("ffe_dwait", "ffe_dhalf", "ffe_dpend")), len(self.had), len(self.had) - best))

    def end(self):
        if self.k:
            self.runs.append(self.k)
        self.k = 0


def play(job):
    busy, secs, seed, machine, shots, floats = job
    import ffplay as P
    import os88marty as M
    rig = P.Rig("ways", "vga", machine, False)
    try:
        g, m, A, G = rig.g, rig.m, rig.A, Glass()
        import ffsurf
        S, np, A = ffsurf, G.np, ffsurf.A
        names = {v: k for k, v in S.model()[0].EV.items()}
        m.pause()
        for _ in range(40):
            m.advance(cycles=P.TICK * 20, exact=True)
            if not m.read(g.eat("ffe_attr"), 1)[0]:
                break
            m.key("Enter")
        step = g.eat("..@ffe_t_phys1")
        m.breakpoints([dict(type="exec", addr=step, log=True, peek=[[g.eat("ffs_nev"), 2], [g.eat("ffs_ev"), 32], [g.eat("ffs_t"), 2]])])
        bot, b = P.Bot("ways", rig.fl, seed), Busy(seed)
        c0 = last = m.status()["cycles"]
        lay = [("cam", "ffe_cam", "H"), ("bx", "ffe_bcx", "H"), ("by", "ffe_bcy", "H"), ("hide", "ffe_hide", "B"), ("frames", "ffe_frames", "H"), ("miss", "ffe_miss", "H"), ("t", "ffs_t", "H"), ("state", "ffs_state", "H"),
               ("dvx", "ffs_dvx", "h"), ("dvy", "ffs_dvy", "h"), ("wet", "ffs_wet", "H"), ("pg", "ffg_st", "B"), ("clip", "ffe_clip", "B"), ("half", "ffe_dhalf", "B"), ("wait", "ffe_dage", "B"), ("attr", "ffe_attr", "B")]
        slots = len(S.SC.SLOTS) - 2
        pics = [S.SC.drawn(k, G.a["sprites"], G.a["pal"]).shape for k in range(S.SC.FIRST["MOUTH"])]
        hots = [(hx, hy) for _, hx, hy in S.SC.pictures(G.a["sprites"], G.a["pal"])]
        rec, events, over_, parts, seen, press = [], [], [], [], {}, []
        cams, n, balls, divers, put = [0], 0, [], [], 0
        words = Words(G, m, g, S.DISPLAYS)
        while last - c0 < secs * HZ:
            c = m.advance(frames=1)["cycles"]
            s = {k: struct.unpack("<" + f, m.read(g.eat(w), 1 + (f in "Hh")))[0] for k, w, f in lay}
            s["c"], s["nd"], s["cur"] = c, m.read(g.vat("fd_nd"), 1)[0], g.word(g.vat("ffv_cur"))
            s["disp"] = S.DISPLAYS[m.read(g.vat("ffv_dcur"), 1)[0] & 1][1]
            r = m.cmd(cmd="bplog")
            assert not r.get("dropped"), "the log ran over"
            for q in r["hits"]:                            # [address, clock, what was peeked]
                v = bytes.fromhex(q[2])
                k = struct.unpack_from("<H", v)[0] // 2
                events += [(q[1], names.get(e >> 8), e & 255) for e in struct.unpack_from("<%dH" % min(k, 16), v, 2)]
            s["loose"] = [struct.unpack_from("<Hhh", z, 10) if z[8] else None for z in [m.read(g.vat("ffv_ls") + 16 * i, 16) for i in range(slots)]]
            if os.environ.get("FF_PUFF") and events and c - events[-1][0] < HZ // 2 and {e[1] for e in events if c - e[0] < HZ // 2} & {"SPLASH", "GULL"}:
                print(len(rec), {e[1] for e in events if c - e[0] < HZ // 2}, "frame", s["frames"], "loose", s["loose"][3], "pic", m.read(g.eat("ffov_pic"), 7).hex(), "need", m.read(g.eat("ffov_need"), 1).hex(), "half",
                      m.read(g.eat("ffov_half"), 1).hex(), "left", g.word(g.eat("ffov_left")), "lhalf", m.read(g.vat("ffv_lhalf"), 1).hex(), "tm", g.word(g.eat("ffo_tm") + 30), "timed", m.read(g.eat("ffov_timed"), 1).hex())
            cams = (cams + [s["cur"]])[-3:]
            cam = G.look(m, cams[::-1])
            now = [(s["bx"] - 18, s["by"] - 15, s["bx"] + 19, s["by"] + 16)] if not s["hide"] else []
            for q in s["loose"]:
                if q:
                    (ph, pw), (hx, hy) = pics[q[0]], hots[q[0]]
                    now.append((q[1] - hx - 4, q[2] - hy - 1, q[1] - hx + pw + 4, q[2] - hy + ph + 1))
            balls, divers = (balls + [now[:1] if not s["hide"] else []])[-6:], (divers + [s["loose"][0]])[-4:]
            over_ = (over_ + [now])[-6:]                   # (the glass is an image or two behind the engine's words)
            over = [q for v in over_ for q in v]
            words.look(cam if not s["attr"] else None, over, s["clip"] != 0xFF)
            who = {}
            s["diver"] = None                              # (where he should be, where he is: only what the glass has)
            if cam is not None and not s["attr"]:
                at = (s["dvx"] + 32 >> 6, (s["dvy"] * 54613 >> 16) + 32 >> 6)
                if cam + 10 <= at[1] < cam + 190:
                    ball = [q for v in balls for q in v] + [(q[1] - 34, q[2] - 34, q[1] + 34, q[2] + 34) for q in s["loose"][1:5] if q]
                    got = [G.swims(q, cam, ball) for q in dict.fromkeys(reversed(divers)) if q] if any(divers) else []
                    s["diver"] = (at, next((q[1:] for q, z in zip([q for q in dict.fromkeys(reversed(divers)) if q], got) if z), None), None in got)
            if cam is not None and not s["attr"]:
                for name in ("pelican", "eyes"):
                    st, raw = G.state(name, cam, over)
                    if st is not None:
                        who[name] = st
                a, b1 = G.state("birds", cam, over, .8)[0], G.state("birds2", cam, over, .8)[0]
                if a is not None and b1 is not None:
                    who["gulls"] = {(x, y) for x in {i for _, i in a} for y in {i for _, i in b1} if (x == 4) != (y == 4)}
                a, b1 = G.state("skin", cam, over, .9)[0], G.state("skin2", cam, over, .9)[0]
                if a is not None and b1 is not None:
                    who["skin"] = a & b1
                    if not (a & b1) and os.environ.get("FF_LOG"):
                        print(len(rec), "skin", sorted(a), "skin2", sorted(b1), "told", list(m.read(g.eat("ffo_fr"), 10)), "owed %x" % g.word(g.vat("ffv_zfst")))
                p = G.clear(G.mpix, cam, over)
                if len(p) == len(G.mpix):
                    got, pal = G.o[p[:, 0] - cam, p[:, 1]], np.full((256, 3), -1)      # what each entry is on this glass: the look's art, and his skin as it is elsewhere
                    pal[:48] = G.art[G.k]
                    for n_ in ("skin", "skin2"):
                        raw = G.state(n_, cam, over, 0)[1]
                        if raw:
                            pal[G.at[n_][0] + raw[0]] = raw[1]
                    ok = set()
                    for k in range(len(G.mval)):
                        z = pal[G.mval[k]]
                        if ((z == got).all(1) | (z[:, 0] < 0)).all():
                            ok.add(k)
                    who["mouth"] = ok
            for k, v in who.items():
                seen[k] = seen.get(k, 0) + 1
                if not v:
                    parts.append((len(rec), k, s["frames"], cam))
                    if len(parts) in (1, 9) and k in ("skin", "eyes", "pelican", "gulls"):      # (which of him is another colour than the rest of its entry: where, and what the module was told)
                        for n_ in {"skin": ("skin", "skin2"), "gulls": ("birds", "birds2")}.get(k, (k,)):
                            for e, px in enumerate(G.px[n_]):
                                px = G.clear(px, cam, over)
                                if len(px):
                                    q_ = [tuple(int(z) for z in G.o[y - cam, x]) for y, x in px]
                                    odd = [(int(x), int(y), c_) for (y, x), c_ in zip(px, q_) if c_ != max(set(q_), key=q_.count)]
                                    if odd:
                                        print("     %s's entry %d is %s, but: %s" % (n_, e, max(set(q_), key=q_.count), odd[:8]))
                        print("     told %s, owed %x, look %d, fits %.2f; loose %s; pic %s" % (list(m.read(g.eat("ffo_fr"), 10)), g.word(g.vat("ffv_zfst")), m.read(g.eat("ffo_pl"), 1)[0], G.fit, s["loose"], m.read(g.eat("ffov_pic"), 7).hex()))
                    if shots and len(parts) < 12:
                        M.write_png_rgb(str(P.OUT.parent / ("whole-%s-%d-%s.png" % ("busy" if busy else "play", len(rec), k))), *m.fbuf())
            s["who"], s["view"] = who, cam
            rec.append(s)
            n += 1
            if s["state"] == A["FFST_OVER"]:
                break
            if floats and s["state"] == A["FFST_PLAY"]:   # (twelve seconds of fifteen on the surface, and the rest of them where a smack sends it)
                m.write(g.eat("ffs_safe_t"), struct.pack("<H", 600))
                if (c - c0) // HZ % 15 < 12 and c > put and (s["wet"] != 1 or not 90 < s["bx"] < 230):
                    put = c + HZ // 2
                    T = S.sim("vga").T
                    m.write(g.eat("ffs_x"), struct.pack("<iihh", (130 + seed * 17 % 60) * 256, (T["wet0"] + T["wet1"]) // 2, 0, 0)), m.write(g.eat("ffo_easy"), bytes(4))
                    m.write(g.eat("ffs_wet"), struct.pack("<H", 1))
                    m.write(g.eat("ffs_reg"), b"\0\0")
            q = rig.look()
            ks = bot.keys((c - last) / HZ, q)
            if floats and q["state"] == A["FFST_PLAY"] and (c - c0) // HZ % 15 < 12:
                ks = set()
            last = c
            ks = set(ks) | (b.keys((c - c0) / HZ, q["state"] == 0) if busy else set())
            if q["state"] == A["FFST_WAIT"] and ks - rig.down and not any(k in rig.down for k in ("Space", "ShiftLeft", "ShiftRight")):
                press.append((m.status()["cycles"], "KEY", 0))
            rig.hold(ks)
        m.breakpoints([])
    finally:
        rig.close()
    return dict(busy=busy, rec=rec, events=events, parts=parts, seen=seen, press=press, machine=machine, c0=c0, floats=floats, words=(words.looks, words.runs + [words.k] * bool(words.k)))


def answers(r):
    """{(what happened, who): [ms, or None]}"""
    import ffsurf
    rec, out = r["rec"], {}
    F = ffsurf.SC.FIRST
    lids = {"open": range(0, 6), "shock": range(6, 12)}

    def has(s, who, want):
        w = s["who"].get(who)
        if who == "feathers":
            return bool(s["loose"][3] and F["FEATHER"] <= s["loose"][3][0] < F["FEATHER"] + 3)
        if who == "splash":
            return bool(s["loose"][3] and F["PUFF"] <= s["loose"][3][0] < F["PUFF"] + 10)
        if w is None:
            return None
        if who == "mouth":
            return bool(w & want)
        if who == "pelican":
            return any((i // 4, i % 4) in want for _, i in w) or None if not w else any((i // 4, i % 4) in want for _, i in w)
        if who == "eyes":
            return any(k < 3 and i in lids.get(q, ()) or q == "shut" and i >= (12 if k < 3 else 0) and i % 4 == 3 for k, i in w for q in want)
        if who == "skin":
            return any(k == 3 and i // 7 == ("blush", "white", "hunt").index(q) for k, i in w for q in want)
    todo = [(c, e, w, v) for c, e, _ in r["events"] if e in WANT for w, v in WANT[e]] + [(c, "KEY", "pelican", {(1, 0), (1, 1)}) for c, _, _ in r["press"]]
    for c, e, who, want in todo:
        got = None
        k = [i for i, s in enumerate(rec) if s["c"] >= c]
        # (what happens to him next, and is taken another way, is that one's to answer)
        other = min((c2 for c2, e2, _ in r["events"] if c2 >= c and e2 != e and e2 in FACES and FACES[e2] != FACES.get(e)), default=1 << 62) if who in ("mouth", "eyes") else 1 << 62
        if not k:
            continue
        blind, c1 = 0, None                                # (from when he can be seen: a view that comes to him later is not late)
        for s in rec[k[0]:]:
            if s["c"] > (c1 or c) + WITHIN * HZ or s["c"] > other + HZ // 35 or c1 and c1 > c + HZ // 4:
                break
            h = has(s, who, want)
            if h is None:
                blind += 1
                c1 = s["c"]
            elif h:
                got = (s["c"] - (c1 or c)) * 1000 / HZ
                break
        if got is None and (blind or other < c + WITHIN * HZ):                          # (out of the view, or under the ball; or something else happened to him)
            continue
        out.setdefault((e, who), []).append(got)
    return out


def report(r):
    rec = r["rec"]
    dt = (rec[-1]["c"] - rec[0]["c"]) / HZ
    print("==== %s, %s: %.0f s, %d finished pictures" % ("AFLOAT" if r["floats"] else "BUSY" if r["busy"] else "PLAYED", r["machine"], dt, len(rec)))
    print("  in parts: %d of %d looks (%s)%s" % (len(r["parts"]), sum(r["seen"].values()), ", ".join("%s %d" % q for q in r["seen"].items()), ": " + str(r["parts"][:12]) if r["parts"] else ""))
    play_ = [i for i in range(1, len(rec)) if rec[i]["frames"] != rec[i - 1]["frames"]]
    fr = (rec[-1]["frames"] - rec[0]["frames"]) & 0xFFFF
    late = (rec[-1]["miss"] - rec[0]["miss"]) & 0xFFFF
    sec = [((rec[min(i + 70, len(rec) - 1)]["t"] - rec[i]["t"]) & 0xFFFF) / 140 / max(1e-9, (rec[min(i + 70, len(rec) - 1)]["c"] - rec[i]["c"]) / HZ) for i in range(0, len(rec) - 71, 7)]
    gaps = [b["c"] - a["c"] for a, b in zip([rec[i] for i in play_], [rec[i] for i in play_[1:]])]
    print("  late %d of %d images (%.1f of 100), the longest one stood %d ms (two refreshes are 29), %.1f images a second; the model's clock %.3f, its worst second %.2f" % (late, fr, 100 * late / max(1, fr), max(gaps) * 1000 / HZ, len(play_) / dt,
          ((rec[-1]["t"] - rec[0]["t"]) & 0xFFFF) / 140 / dt, min(sec)))
    # A PAGE WITH PART OF ANOTHER: from the first row of a new one that the glass gets to the last (the module's rows still to go, [fd_nd], after the engine has sent it: [ffg_st] is FFG_LIVE again)
    runs, k, was, new = [], 0, 0, False
    for s in rec:
        if was == 2 and s["pg"] == 0:
            new, k, at_ = True, 0, (s["c"], s["cam"], s["by"], s["nd"])
        was = s["pg"]
        if new:
            # (while any of the display is in the view, and from its first rows on: under a ball that lies on it the old one stands, whole)
            k += s["disp"] < s["cam"] + 200 and s["disp"] + 48 > s["cam"] and s["nd"] < at_[3]
            if os.environ.get("FF_PAGE") and k > 20:
                print("     page", at_, k, "cam", s["cam"], "ball", s["bx"], s["by"], "rows", s["nd"], "state", s["state"], "clip", s["clip"], "half", s["half"], "wait", s["wait"])
            if not s["nd"] or s["pg"]:
                runs.append(k * 1000 / 70)
                new = False
    runs = sorted(v for v in runs if v)
    d = [s for s in rec if s["diver"] and not s["diver"][2]]
    if d:
        out = [s for s in d if not s["diver"][1]]
        far = sorted(max(abs(a[0] - b[0]), abs(a[1] - b[1])) for a, b, _ in (s["diver"] for s in d) if b)
        gone = stood = 0
        since = off = None
        for s in rec:                                      # (how long: not there; there, and where he was, while the model had him elsewhere)
            v = s["diver"]
            if not v or v[2]:
                off, since = None, since if v else None
                continue
            off = (off or s["c"]) if not v[1] else None
            gone = max(gone, s["c"] - off if off else 0)
            if v[1] and (since is None or since[0] != v[1]):
                since = v[1], s["c"]
            elif v[1] and max(abs(v[0][0] - v[1][0]), abs(v[0][1] - v[1][1])) > 2:
                stood = max(stood, s["c"] - since[1])
        moves = sum(1 for a, b in zip(d, d[1:]) if a["diver"][1] and b["diver"][1] and a["diver"][1] != b["diver"][1])
        print("  the diver: %d looks with him in the view, not there in %d (%.1f of 100), the longest %d ms; %.1f moves a second, the longest he stood %d ms; behind by %d pixels in the middle, %d at the 95th, %d at the worst" % (
              len(d), len(out), 100 * len(out) / len(d), gone * 1000 / HZ, moves * 70 / len(d), stood * 1000 / HZ, far[len(far) // 2] if far else 0, far[len(far) * 95 // 100] if far else 0, far[-1] if far else 0))
    print("  the display: %d new pages in the view; from its first rows on the glass to its last %d ms in the middle and %d at the worst" % (len(runs), runs[len(runs) // 2] if runs else 0, runs[-1] if runs else 0))
    n, runs = r["words"]
    runs = sorted(runs)
    print("  the words: %d looks at a display with nothing over it; IN PARTS OF TWO PAGES %d times, %d ms in the middle and %d at the worst" % (n, len(runs), runs[len(runs) // 2] * 1000 / 70 if runs else 0, runs[-1] * 1000 / 70 if runs else 0))
    return not r["parts"]


def soon(rs):
    """How soon, over all the games that were asked for."""
    print("  how soon the whole of an answer is on the glass, ms:")
    all_ = {}
    for r in rs:
        for k, v in answers(r).items():
            all_.setdefault(k, []).extend(v)
    for (e, who), v in sorted(all_.items(), key=lambda q: (q[0][1], q[0][0])):
        ok = sorted(q for q in v if q is not None)
        print("    %-9s at %-9s %s" % (who, e.lower(), "%3d of %3d; middle %4d, worst %4d" % (len(ok), len(v), ok[len(ok) // 2], ok[-1]) if ok else "none of %d" % len(v)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--busy", action="store_true")
    ap.add_argument("--both", action="store_true")
    ap.add_argument("--floats", action="store_true")
    ap.add_argument("--shots", action="store_true")
    ap.add_argument("--secs", type=float, default=40)
    ap.add_argument("--seed", default="1", help="or several, with commas")
    ap.add_argument("--machine", default="os8088_xt_vga_sb_pvga1a")
    a = ap.parse_args()
    os.chdir(ROOT)
    jobs = [(b, a.secs, int(z), a.machine, a.shots, a.floats) for z in a.seed.split(",") for b in ((False, True) if a.both else (a.busy,))]
    if len(jobs) > 1:
        with mp.get_context("spawn").Pool(3) as p:
            got = p.map(play, jobs, 1)
    else:
        got = [play(jobs[0])]
    ok = [report(r) for r in got]
    for busy in sorted({r["busy"] for r in got}):
        print("==== %s" % ("BUSY" if busy else "PLAYED"))
        soon([r for r in got if r["busy"] == busy])
    return 0 if all(ok) else 1


if __name__ == "__main__":
    sys.exit(main())
