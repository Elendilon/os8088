#!/usr/bin/env python3
"""A DISPLAY CHANGES ITS PAGE: how long is it parts of two, and how long does it wait to begin (FLIPPER-SPEC 126.8)? EIGHT WAYS played on any card, read off the glass at every refresh.

    python3 tests/flipper/ffparts.py [vga cga herc] [--busy | --both] [--secs 45] [--seed 21,11] [--log]

Every look at a display that is whole in a view that stands, with no ball by it, is held against every canvas the module has had of late.
  parts    from the first look at which it is no one canvas to the first at which it is: how often, in images and ms. The owner: a VGA at once; a CGA and a Hercules in two images, three or four if need be
  begins   from the image in which the module has all of a page to the first of it on the glass; and to all of it
Exit 1 when a change took longer than --most images (5).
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
MACHINE = dict(vga="os8088_xt_vga_sb_pvga1a", cga="os8088_5150_sb_gla", herc="os8088_5150_herc_sb_gla")


def play(job):
    card, busy, secs, seed, log = job
    import numpy as np
    import ffdmd
    import ffo1
    import ffo1c
    import ffplay as P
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
        pic = (ffo1 if card == "vga" else ffo1c).Picture(card)
        if card == "herc":                         # (finds where the field sits)
            for _ in range(40):
                m.advance(frames=3)
                pic.wrong(pic.observed(m), pic.expect(g.state()))
                if pic.yoff is not None:
                    break
        d, mode, at = pic.d, m.read(g.vat("ffv_dmode"), 1)[0], None
        n, px = (72, 8) if card == "herc" else (48, 4)
        bot, b = P.Bot("ways", rig.fl, seed), W.Busy(seed)
        byte, word = lambda w: m.read(g.eat(w), 1)[0], lambda w: g.word(g.eat(w))          # noqa: E731
        c0 = last = m.status()["cycles"]
        had, cams, balls, runs, run, looks, pages, page, wasst, unknown = [], [], [], [], None, 0, [], None, 0, 0
        while last - c0 < secs * HZ:
            c = m.advance(frames=1)["cycles"]
            clip, st, fr = byte("ffe_clip") != 255, byte("ffg_st"), word("ffe_frames")
            if at is None and not clip:
                at = g.vbase + g.word(g.vat("fd_src"))
            if at:
                v = m.read(at, 384)
                if not had or had[-1][0] != v:
                    had = (had + [(v, np.array(ffdmd.render(card, v, mode, 80 if card == "vga" else 0), dtype=np.uint8))])[-400:]
            if wasst and not st and not clip:      # THE MODULE HAS A PAGE, all of it
                page = dict(c=c, fr=fr, v=had[-1][0], old=had[0][0], began=None)
            wasst = st
            cams = (cams + [word("ffe_cam")])[-8:]
            balls = (balls + [None if byte("ffe_hide") else (word("ffe_bcx"), word("ffe_bcy"))])[-6:]
            now = None
            seen = list(dict.fromkeys(reversed(cams if card == "vga" else cams[-5:])))      # (the views the glass may have: a VGA's has to stand)
            if at and (card != "vga" or len(seen) == 1) and not clip and not byte("ffe_attr"):
                for i, (bx, by) in enumerate(d["disp"]):
                    if max(seen) <= by and by + n <= min(seen) + d["view"] and not any(q and by - 40 < q[1] < by + n + 40 for q in balls):
                        now = i, bx, by
            if now:
                i, bx, by = now
                o = pic.observed(m)
                y0, x0 = pic.yoff if card == "herc" else (0, 0)
                w = had[-1][1].shape[1]
                cut = [o[y0 + by - q:y0 + by - q + n, x0 + bx * px:x0 + bx * px + w] for q in dict.fromkeys(z + e for z in seen for e in ((0,) if card == "vga" else (0, -1, 1, -2, 2))) if 0 <= by - q and by - q + n <= d["view"]]      # (a small card's view moves by half rows)
                k = None
                if card == "vga":
                    for j in range(len(had) - 1, -1, -1):
                        cols = [set(np.unique(cut[0][had[j][1] == q]).tolist()) for q in np.unique(had[j][1])]
                        if all(len(q) == 1 for q in cols) and len(set(map(frozenset, cols))) == len(cols):
                            k = j
                            break
                    known = True
                else:                              # (a row at a time: a glass that is parts has every row of it from some canvas, and one that is neither was read at another view)
                    all_, known = np.stack([q for _, q in had]), False
                    for o in cut:
                        rows = ((all_ == o) | (o == 9)).reshape(len(had), 24, -1).all(-1)
                        full = np.flatnonzero(rows.all(1))
                        if rows.any(0).all():
                            known, mix = True, rows
                        if len(full):
                            k = int(full[-1])
                            break
                if k is None and not known:
                    if log:
                        print("  look %d: no canvas's rows" % looks)
                    run = page = None
                    unknown += 1
                    continue_ = True
                else:
                    continue_ = False
                looks += not continue_
                if k is None and m.read(g.vat("fd_nd"), 1)[0] == 24:
                    k = -1                         # (every row is owed: a clip's last picture)
                if continue_:
                    pass
                elif k is None:
                    run = run or dict(c=c, fr=fr, by=by)
                    if log:
                        which = [int(np.flatnonzero(mix[:, y])[-1]) - len(had) for y in range(24)] if card != "vga" else []
                        print("  look %d: parts; images %d, owes %d, held %s, view %d, display %d, frame %d; its rows are of the canvas so many back: %s" % (
                            looks, fr - run["fr"], m.read(g.vat("fd_nd"), 1)[0], m.read(g.vat("ffv_dhold"), 1)[0] if "ffv_dhold" in g.v else "-", cams[-1], by, fr, which))
                elif run:
                    runs.append((fr - run["fr"] & 0xFFFF, (c - run["c"]) * 1000 / HZ))
                    run = None
                if page and k is not None and k >= 0 and had[k][0] == page["v"]:
                    pages.append(((c - page["c"]) * 1000 / HZ, fr - page["fr"] & 0xFFFF))
                    page = None
            else:
                run = None                         # (the view or the ball came by: not known)
                page = None
            if word("ffs_state") == 4:
                break
            q = rig.look()
            ks = set(bot.keys((c - last) / HZ, q)) | (b.keys((c - c0) / HZ, q["state"] == 0) if busy else set())
            last = c
            rig.hold(ks)
        late, fr = word("ffe_miss"), word("ffe_frames")
    finally:
        rig.close()
    return card, busy, seed, looks, runs, pages, late, fr, unknown


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["vga", "cga", "herc"])
    ap.add_argument("--busy", action="store_true")
    ap.add_argument("--both", action="store_true")
    ap.add_argument("--secs", type=float, default=45)
    ap.add_argument("--seed", default="21,11")
    ap.add_argument("--most", type=int, default=5)
    ap.add_argument("--log", action="store_true")
    a = ap.parse_args()
    os.chdir(ROOT)
    jobs = [(c, b, a.secs, int(s), a.log) for c in a.cards for b in ((False, True) if a.both else (a.busy,)) for s in a.seed.split(",")]
    ok = True
    with mp.get_context("spawn").Pool(min(len(jobs), 3)) as p:
        for card, busy, seed, looks, runs, pages, late, fr, unknown in p.imap(play, jobs):
            r, z, t = sorted(q for q, _ in runs), sorted(q for _, q in runs), sorted(q for q, _ in pages)
            ok &= not r or r[-1] <= a.most
            print("==== %s, %s, seed %d: %d looks (%d more not known); PARTS OF TWO %d times, images %s, %d ms at the worst; a page the module had: all of it on the glass in the middle %d ms, at the worst %d, of %d; late %d of %d" % (
                card, "busy" if busy else "played", seed, looks, unknown, len(r), r, z[-1] if z else 0, t[len(t) // 2] if t else 0, t[-1] if t else 0, len(t), late, fr))
    return not ok


if __name__ == "__main__":
    sys.exit(main())
