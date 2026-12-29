#!/usr/bin/env python3
"""EIGHT WAYS ON A VGA: DOES EVERY CLIP HAVE ITS END (FLIPPER-SPEC 126.4)? Each of the ten is made to play, in a game with the Shift keys going, and what its display shows is read off the finished
picture of every refresh and held against the clip's own pictures and the page behind it.

    python3 tests/flipper/ffclips.py [gondola flat ...] [--machine os8088_xt_vga_sb_pvga1a] [--shots]

Told, a clip:
  its last    how long its last picture stood there, whole; it is to be a third of a second
  after it    from the first refresh without it to the first with the whole of the page that is up then, and how long the display had part of one picture and part of another meanwhile
    ... --twice                            # a hold behind a hold, which begins so many tenths after the one before it is over: the same clip, and another. How many pictures of the second are seen, whole
Only a display that is all in the view, with no ball by it, is judged. Exit 1 when a last picture never stood whole, or for less than 0.3 s while its display was in the view.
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
#            where the ball is (units; or the model's own place for it), and which display
AT = dict(gondola=("gondola_out", 0), hang=((120, 210), 0), sunset=((120, 210), 0), spout=((160, 742), 1), gold=("gold_out", 1), pearl=("clam_out", 1), scoop=("pelican_out", 0), hook=("boy_out", 0))


GAPS = (.1, .5, 1.0, 1.5, 3.0)
PAIRS = (("gondola", "gondola"), ("gondola", "scoop"), ("gold", "gold"), ("scoop", "hook"))


def twice(job):
    """(the first's name, the second's), a machine -> [(gap, the second's pictures seen whole, the soonest, the last of them stood)]"""
    (one, two), machine = job
    import ffscene as X
    import ffdmd
    import ffsurfshow as SH
    s, out = X.Stage(machine), []
    try:
        g, m, G, S, sim = s.g, s.m, s.G, s.S, s.sim
        np, A = G.np, S.A
        dac = np.array([(4, 2, 0), (20, 13, 3), (40, 26, 6), (63, 42, 10)])
        see = lambda b: (np.frombuffer(bytes(b), np.uint8)[:, None] >> np.array([6, 4, 2, 0]) & 3).reshape(24, 64)      # noqa: E731

        def hold(name, left=None):
            at, on = AT[name]
            why = SH.CLIPS.index(name) + 1
            s.ball(*sim.T[at])
            s.w("safe_t", 600), s.w("timer", left or sim.K["HOLD"][why]), s.w("hold", why), s.w("clipon", on), s.w("clip", why), s.w("state", A["FFST_HOLD"])
        fr = [see(b) for b in ffdmd.load(SH.DIR / "clips" / (two + ".json"))[1]]
        for gap in GAPS:
            hold(one, 70)                                  # (half a second of it left)
            for _ in range(200):
                m.advance(frames=1)
                if g.word(g.eat("ffs_state")) != A["FFST_HOLD"]:
                    break
            m.advance(cycles=int(gap * HZ), exact=True)
            hold(two)
            c0, seen, firsts, stood = m.status()["cycles"], [], None, 0
            while True:
                cam = s.look()
                t = (s.c - c0) / HZ
                x, y = S.DISPLAYS[AT[two][1]]
                if cam is not None and cam <= y and y + 48 <= cam + 200 and not any(abs(by + 16 - y - 24) < 42 for _, by, _, _ in s.over):
                    d = np.abs(G.o[y - cam:y - cam + 48:2, x:x + 128:2][:, :, None, :] - dac).sum(-1).argmin(-1)
                    k = next((k for k, f in enumerate(fr) if (f == d).all() and k >= (seen[-1] if seen else 0)), None)
                    if k is not None:
                        late = t * 12 - k
                        if k < len(fr) - 1 and -2 < late < 8 and (not seen or k > seen[-1]):      # (its own, in its time: not what stood there)
                            seen.append(k)
                            firsts = firsts or t
                    stood += bool((fr[-1] == d).all()) and t * 12 > len(fr) - 1
                if t > len(fr) / 12 + .8:
                    break
            out.append((gap, len(seen), len({f.tobytes() for f in fr[:-1]}), firsts, stood * 1000 / 70))
            s.w("clip", 0), s.w("state", 0), s.w("hold", 0)
            s.ball(160 * 256, 40000)
            s.go(1.6)
    finally:
        s.rig.close()
    return one, two, out


def play(job):
    names, machine, shots = job
    import ffplay as P
    import ffwhole as W
    import ffdmd
    import ffsurfshow as SH
    import os88marty as M
    rig, out = P.Rig("ways", "vga", machine, False), []
    try:
        g, m, A = rig.g, rig.m, rig.A
        G = W.Glass()
        np, S = G.np, G.S
        A, sim = S.A, S.sim("vga")
        dac = np.array([(4, 2, 0), (20, 13, 3), (40, 26, 6), (63, 42, 10)])
        see = lambda b: (np.frombuffer(bytes(b), np.uint8)[:, None] >> np.array([6, 4, 2, 0]) & 3).reshape(24, 64)      # noqa: E731
        w = lambda n, *v: m.write(g.eat("ffs_" + n), struct.pack("<%dH" % len(v), *(q & 0xFFFF for q in v)))              # noqa: E731
        m.pause()
        for _ in range(40):
            m.advance(cycles=P.TICK * 20, exact=True)
            if not m.read(g.eat("ffe_attr"), 1)[0]:
                break
            m.key("Enter")
        rig.hold({"ShiftLeft"})
        m.advance(cycles=HZ // 2, exact=True)
        rig.hold(set())
        m.advance(cycles=HZ // 2, exact=True)
        for name in names:
            i = SH.CLIPS.index(name)
            fr = [see(b) for b in ffdmd.load(SH.DIR / "clips" / (name + ".json"))[1]]
            why = i + 1
            busy, rec, keys = W.Busy(why), [], set()
            for q in ("waves", "safe_t"):
                w({"waves": "wave"}.get(q, q), 0)
            if name in AT:
                at, on = AT[name]
                x, y = (v / 256 for v in sim.T[at]) if isinstance(at, str) else at
                x, y = int(x), int(y)
                m.write(g.eat("ffs_x"), struct.pack("<iihh", x * 256, y * 256, 40, 40)), m.write(g.eat("ffo_easy"), bytes(4))
                w("wet", sim.depth(y * 256)), w("reg", 0)
                w("state", A["FFST_PLAY"]), w("safe_t", 600)
                m.advance(cycles=HZ // 3, exact=True)
                m.write(g.eat("ffs_x"), struct.pack("<iihh", x * 256, y * 256, 40, 40)), m.write(g.eat("ffo_easy"), bytes(4))
                w("wet", sim.depth(y * 256))
                w("timer", sim.K["HOLD"][why]), w("hold", why), w("clipon", on), w("clip", why), w("state", A["FFST_HOLD"])
            elif name == "flat":
                on = 1
                w("safe_t", 0), w("ball", 1)
                m.write(g.eat("ffs_x"), struct.pack("<iihh", 150 * 256, 560 * 307, 0, 0)), m.write(g.eat("ffo_easy"), bytes(4))
                w("wet", 2), w("reg", 0), w("state", A["FFST_PLAY"]), w("clip", 0), w("air", 40)
            else:
                on = 0
                w("safe_t", 0), w("ball", 3), w("extra", 0), w("fed", 0)
                m.write(g.eat("ffs_x"), struct.pack("<iihh", 40 * 256, 94600, 0, 0)), m.write(g.eat("ffo_easy"), bytes(4))
                w("wet", 1), w("reg", 0), w("state", A["FFST_PLAY"]), w("clip", 0)
            c0 = last = m.status()["cycles"]
            ended, balls, cams = None, [], []
            while last - c0 < 12 * HZ:
                c = m.advance(frames=1)["cycles"]
                clip = g.word(g.eat("ffs_clip"))
                if clip == why:
                    ended = None
                    on = g.word(g.eat("ffs_clipon"))
                    began = True
                elif rec and any(r["on"] for r in rec) and ended is None:
                    ended = c
                over = name == "gameover" and clip and c - c0 > 9 * HZ
                cur = g.word(g.vat("ffv_cur"))
                x, y = S.DISPLAYS[on]
                hide = m.read(g.eat("ffe_hide"), 1)[0]
                balls = (balls + [None if hide else (g.word(g.eat("ffe_bcx")), g.word(g.eat("ffe_bcy")))])[-4:]
                cams = (cams + [cur])[-4:]
                cur = G.look(m, cams[::-1])               # (the finished picture is an image or two behind the engine's word of the view)
                o, cur = G.o, 999 if cur is None else cur
                r = dict(c=c, on=clip == why, seen=cur <= y and y + 48 <= cur + 200, dots=None, eng=m.read(g.eat("ffe_clip"), 1)[0], k=g.word(g.eat("ffe_clipk")))
                if r["seen"] and not any(b and abs(b[1] - y - 24) < 42 and x - 20 < b[0] < x + 148 for b in balls):
                    d = o[y - cur:y - cur + 48:2, x:x + 128:2]
                    near = np.abs(d[:, :, None, :] - dac).sum(-1)
                    r["dots"], r["odd"] = near.argmin(-1), int((near.min(-1) > 4).sum())
                r["text"] = see(m.read(g.vat("ffv_dbss"), 384))
                r["st"] = (m.read(g.eat("ffg_st"), 1)[0], m.read(g.eat("ffe_dhalf"), 1)[0], m.read(g.vat("fd_nd"), 1)[0], m.read(g.eat("ffe_dpend"), 1)[0], g.word(g.eat("ffe_cam")))
                rec.append(r)
                if ended and c - ended > 1.6 * HZ or over:
                    break
                ks = busy.keys((c - c0) / HZ, name not in ("flat", "gameover"))
                rig.hold(ks)
                last = c
            rig.hold(set())
            L = fr[-1]
            whole = [None if r["dots"] is None else bool((r["dots"] == L).all()) for r in rec]
            due = next((k for k, r in enumerate(rec) if r["k"] >= len(fr)), 0)       # (one that is like an earlier picture of the clip is looked at from when it is due)
            first = next((k for k, v in enumerate(whole) if v and k >= due), None)
            res = dict(name=name, n=len(fr), looks=sum(r["dots"] is not None for r in rec), odd=max((r.get("odd", 0) for r in rec), default=0))
            if first is not None:
                k = first
                while k < len(rec) and whole[k] is not False and whole[k] is not None:
                    k += 1
                res["stood"] = (rec[k - 1]["c"] - rec[first]["c"]) * 1000 / HZ + 14
                res["left"] = k < len(rec) and whole[k] is None
                res["model"] = (rec[first]["c"] - (ended or rec[first]["c"])) * 1000 / HZ
                res["mixed"] = 0
                j = k
                while j < len(rec) and rec[j]["dots"] is not None and not (rec[j]["dots"] == rec[j]["text"]).all():
                    j += 1
                    res["mixed"] += 1000 / 70
                res["came"] = j < len(rec) and rec[j]["dots"] is not None
            else:
                best = max(((r["dots"] == L).all(1).sum(), -k) for k, r in enumerate(rec) if r["dots"] is not None) if res["looks"] else None
                res["best"] = best and int(best[0])
            out.append(res)
            if os.environ.get("FF_LOG"):
                for k, r in enumerate(rec):
                    if r["on"] and not rec[max(0, k - 1)]["on"] or ended and abs(r["c"] - ended) < HZ and k % 3 == 0:
                        print(name, k, "model", r["on"], "eng", r["eng"], "k", r["k"], "rows of its last", None if r["dots"] is None else int((r["dots"] == L).all(1).sum()), "of the page", None if r["dots"] is None else int((r["dots"] == r["text"]).all(1).sum()), "st half nd pend cam", r["st"])
            if shots and first is None:
                M.write_png_rgb(str(P.OUT.parent / ("clip-%s.png" % name)), *m.fbuf())
            w("clip", 0)
            if name == "gameover":
                break
            m.advance(cycles=HZ // 2, exact=True)
            if g.word(g.eat("ffs_state")) == A["FFST_WAIT"]:
                rig.hold({"ShiftLeft"})
                m.advance(cycles=HZ // 2, exact=True)
                rig.hold(set())
                m.advance(cycles=HZ // 3, exact=True)
    finally:
        rig.close()
    return out


def main():
    import ffsurfshow as SH
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("clips", nargs="*")
    ap.add_argument("--machine", default="os8088_xt_vga_sb_pvga1a")
    ap.add_argument("--shots", action="store_true")
    ap.add_argument("--twice", action="store_true")
    a = ap.parse_args()
    os.chdir(ROOT)
    if a.twice:
        with mp.get_context("spawn").Pool(3) as p:
            got = p.map(twice, [(q, a.machine) for q in PAIRS], 1)
        ok = True
        for one, two, v in got:
            for gap, n, of, first, stood in v:
                good = n >= of // 3 and stood >= 250
                ok &= good
                print("%-8s %.1f s behind %-8s %2d of its %2d pictures seen whole, the first after %s ms; its last stood %4d ms%s" % (two, gap, one, n, of, first and int(first * 1000), stood, "" if good else "   NOT PLAYED"))
        print("ok" if ok else "FAILED")
        return 0 if ok else 1
    names = [n for n in SH.CLIPS if not a.clips or n in a.clips]
    jobs = [(q, a.machine, a.shots) for q in (names[0::3], names[1::3], names[2::3]) if q]
    with mp.get_context("spawn").Pool(3) as p:
        got = sorted((r for v in p.map(play, jobs, 1) for r in v), key=lambda r: names.index(r["name"]))
    ok = True
    for r in got:
        if "stood" in r:
            good = r["stood"] >= 300 or r["left"]
            print("%-9s its last picture stood whole for %4d ms%s (from %d ms after the ball was let go); after it, part of two for %d ms%s%s" % (
                r["name"], r["stood"], ", then the view or a ball left it" if r["left"] else "", r["model"], r["mixed"], "" if r["came"] else ", and the page not whole while it was looked at", "" if good else "   CUT"))
        else:
            good = not r["looks"]
            print("%-9s its last picture was never whole: %s   CUT" % (r["name"], "its display was not looked at" if not r["looks"] else "%d rows of 24 at the best, in %d looks" % (r["best"], r["looks"])))
        ok &= good
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
