#!/usr/bin/env python3
"""WHO IS THERE WHEN HE SHOULD BE (FLIPPER-SPEC 126.15)? EIGHT WAYS played on a CGA or a Hercules, asked at every refresh: the rule has half of him or more in the view - has the glass?

    python3 tests/flipper/ffthere.py [cga herc] [--secs 60] [--seed 21,11] [--busy] [--hang] [--log]

  the diver   seconds in which he should be seen, and how many of them he is not; every time he goes while he should be there, how long he is gone and where the ball and he were
  the gulls   how long one stands in one place
  --hang      HANG EIGHT all the time: his two beats are on the glass by turns, how long each (a CGA)
  the looks   every change of the CGA's two registers, and what the ball was at
Exit 1 when the diver is gone for more than --most of those seconds (10%), all of a card's games together, for longer than 0.7 s at once, or a beat is shorter than 0.15 s or longer than 0.32.
"""
import argparse
import multiprocessing as mp
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
HZ = 4772727
MACHINE = dict(cga="os8088_5150_sb_gla", herc="os8088_5150_herc_sb_gla")
DIVER = 3


def play(job):
    card, busy, secs, seed, hang = job
    import ffplay as P
    import ffsurf
    import ffwhole as W
    rig = P.Rig("ways", card, MACHINE[card], False)
    try:
        g, m = rig.g, rig.m
        m.pause()
        for _ in range(40):
            m.advance(cycles=P.TICK * 20, exact=True)
            if not m.read(g.eat("ffe_attr"), 1)[0]:
                break
            m.key("Enter")
        view = ffsurf.describe().D[card]["view"] if hasattr(ffsurf.describe(), "D") else (195 if card == "cga" else 312)
        bot, b = P.Bot("ways", rig.fl, seed), W.Busy(seed)
        byte, word = lambda w: m.read(g.eat(w), 1)[0], lambda w: g.word(g.eat(w))          # noqa: E731
        c0 = last = m.status()["cycles"]
        should = gone = 0
        run, runs, lost, stood, looks, mood = None, [], {}, {}, [], None
        while last - c0 < secs * HZ:
            if hang:
                m.write(g.eat("ffs_hang_t"), (9000).to_bytes(2, "little"))
            c = m.advance(frames=1)["cycles"]
            dt = (c - last) / HZ
            clip = byte("ffe_clip") != 255
            x, y, cam = word("ffs_dvx") >> 6, round(word("ffs_dvy") / 76.8), word("ffe_cam")
            line = max(378, y) if card == "cga" else max(590, y * 399 >> 8)
            here = not clip and cam <= line <= cam + view and 12 <= x <= 308
            shown = word("ffox_lp") if False else g.word(g.eat("ffox_lp") + 2 * DIVER)
            if here:
                should += dt
                if shown >= 0xFE:
                    gone += dt
                    run = run or [c, (word("ffe_bcx"), word("ffe_bcy")), (x, line), cam]
            if run and (not here or shown < 0xFE):
                runs.append(((c - run[0]) / HZ, *run[1:], "back" if here else "out of the view"))
                run = None
            for k in range(3):
                now = g.word(g.eat("ffox_lp") + 2 * k), g.word(g.eat("ffox_lx") + 2 * k), g.word(g.eat("ffox_ll") + 2 * k)
                q = stood.setdefault(k, [now, c, 0.0])
                if q[0] != now or clip:
                    if now[0] < 0xFE and q[0][0] < 0xFE:
                        q[2] = max(q[2], (c - q[1]) / HZ)
                    q[0], q[1] = now, c
            v = byte("ffo_mooded")
            if v != mood:
                looks.append((round((c - c0) / HZ, 2), v, "state %d path %d hang %d wave %d y %d" % (byte("ffs_state"), byte("ffs_path"), word("ffs_hang_t"), word("ffs_wave"), word("ffe_bcy"))))
                mood = v
            if word("ffs_state") == 4:
                break
            q = rig.look()
            ks = set(bot.keys(dt, q)) | (b.keys((c - c0) / HZ, q["state"] == 0) if busy else set())
            last = c
            rig.hold(ks)
        late, fr = word("ffe_miss"), word("ffe_frames")
    finally:
        rig.close()
    return card, busy, seed, should, gone, runs, {k: round(v[2], 2) for k, v in stood.items()}, looks, late, fr


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["cga", "herc"])
    ap.add_argument("--secs", type=float, default=60)
    ap.add_argument("--seed", default="21,11")
    ap.add_argument("--busy", action="store_true")
    ap.add_argument("--hang", action="store_true")
    ap.add_argument("--most", type=float, default=10)
    ap.add_argument("--log", action="store_true")
    a = ap.parse_args()
    os.chdir(ROOT)
    ok, by = True, {}
    with mp.get_context("spawn").Pool(4) as p:
        for card, busy, seed, should, gone, runs, stood, looks, late, fr in p.imap(play, [(c, a.busy, a.secs, int(s), a.hang) for c in a.cards for s in a.seed.split(",")]):
            runs.sort(reverse=True)
            print("%s, seed %d%s: the diver should be seen for %.1f s and is not for %.1f (%.0f%%), %d times, the longest %s; a gull stands %s s at the most; late %d of %d" % (
                card, seed, ", always flipping" if busy else "", should, gone, 100 * gone / max(should, .01), len(runs), ["%.2f" % r[0] for r in runs[:5]], stood, late, fr))
            for r in runs[:12 if a.log else 0]:
                print("    gone %.2f s: the ball at %s, he at %s, view %d, then %s" % r)
            for q in looks if a.log else ():
                print("    at %.2f the look is %d: %s" % q)
            if a.hang and card == "cga":
                t = [q for q in looks if "hang 0" not in q[2]]
                beats = sorted(v[0] - u[0] for u, v in zip(t, t[1:]) if {u[1], v[1]} <= {2, 3})
                print("    his beats: %d, %.2f to %.2f s each" % (len(beats), beats[0], beats[-1]))
                ok &= .15 <= beats[0] and beats[-1] <= .32
            ok &= not any(r[0] > .7 for r in runs)    # (he comes late into the view's last lines, somebody flipping: 0.63 and 0.55 s at the most of six games, 126.21)
            by[card] = by.get(card, (0, 0))[0] + gone, by.get(card, (0, 0))[1] + should
    for card, (gone, should) in by.items():        # (a game has him in its view for 3 to 25 s: two short waits are 7% of one)
        print("%s: gone for %.1f of %.1f s, %.0f%%" % (card, gone, should, 100 * gone / max(should, .01)))
        ok &= gone * 100 <= a.most * should
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
