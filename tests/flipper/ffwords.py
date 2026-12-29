#!/usr/bin/env python3
"""EIGHT WAYS ON A VGA: WHY A PAGE'S WORDS COME LATE (FLIPPER-SPEC 126). A game played; every image, what a page on its way to the display waited for.

    python3 tests/flipper/ffwords.py [--busy] [--both] [--secs 60] [--seed 21,22] [--machine os8088_xt_vga_sb_pvga1a] [--list 12]

A page is late from the image in which the game means another one (a message that is new, or the page asked for is not the one that stands) to the image in which the module has all of it. Its images, by what
happened to it in each: `strike`, not asked for a flipper had struck; `no time`, not asked for the image had under FFE_OWNMIN left; `put off`, asked and put off by FSW_DRAW; `too dear`, its next thing did not
fit; `glass`, all drawn, and the glass had half of the one before; `went on`, some of it was drawn or sent. A page behind a clip is not counted.
"""
import argparse
import collections
import multiprocessing as mp
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
HZ = 4772727
LAY = [("m", "ffow_m", "B"), ("want", "ffow_pg", "B"), ("pg", "ffg_pg", "B"), ("st", "ffg_st", "B"), ("op", "ffg_op", "H"), ("y", "ffg_y", "B"), ("left", "ffe_dleft", "H"), ("over", "ffow_over", "B"), ("hot", "ffe_hot", "B"),
       ("dst", "ffe_dst", "B"), ("half", "ffe_dhalf", "B"), ("clip", "ffe_clip", "B"), ("state", "ffs_state", "H"), ("long", "ffe_long", "B"), ("pend", "ffe_dpend", "B"), ("dwait", "ffe_dwait", "B"), ("frames", "ffe_frames", "H"),
       ("attr", "ffe_attr", "B"), ("cam", "ffe_cam", "H"), ("side", "ffow_side", "B")]


def play(job):
    busy, secs, seed, machine, cost = job
    import ffplay as P
    import ffwhole as W
    rig = P.Rig("ways", "vga", machine, False)
    try:
        g, m = rig.g, rig.m
        m.pause()
        for _ in range(40):
            m.advance(cycles=P.TICK * 20, exact=True)
            if not m.read(g.eat("ffe_attr"), 1)[0]:
                break
            m.key("Enter")
        peek = [[g.eat(w), struct.calcsize(f)] for _, w, f in LAY]
        fmt = "<" + "".join(f for *_, f in LAY)
        at = {g.eat(n): k for n, k in (("ffow_draw", "ask"), ("ffe_dpart", "done"), ("..@ffe_t_end", "end"), ("..@ffe_t_dlate", "late"))}
        if cost:                                  # (what a piece takes, by its kind: from the look at the clock to the next thing)
            at = {g.eat("ffg_time.r"): "time", g.eat("ffg_next"): "next", g.eat("ffg_draw"): "draw", g.eat("ffg_rows"): "rows", g.eat("ffg_time"): "ask"}
            peek = [[g.eat("ffg_op"), 2], [g.eat("ffg_st"), 1], [g.eat("ffg_part"), 1], [g.eat("ffg_ops"), 144]]
        m.breakpoints([dict(type="exec", addr=a, log=True, peek=peek) for a in at])
        bot, b, out = P.Bot("ways", rig.fl, seed), W.Busy(seed), []
        c0 = last = m.status()["cycles"]
        while last - c0 < secs * HZ:
            c = m.advance(cycles=P.TICK, exact=True)["cycles"]
            q = rig.look()
            ks = set(bot.keys((c - last) / HZ, q)) | (b.keys((c - c0) / HZ, q["state"] == 0) if busy else set())
            last = c
            rig.hold(ks)
            r = m.cmd(cmd="bplog")
            assert not r.get("dropped"), "the log ran over"
            out += [(at[h[0]], h[1], bytes.fromhex(h[2])) for h in r["hits"]] if cost else [(at[h[0]], h[1], dict(zip([k for k, *_ in LAY], struct.unpack(fmt, bytes.fromhex(h[2]))))) for h in r["hits"]]
            if q["state"] == 4:
                break
    finally:
        rig.close()
    if cost:
        return busy, seed, [(k, c, v[2], kind(v, g.e["ffg_ops"])) for k, c, v in out]
    return busy, seed, out


def kind(v, base):
    """The op the module of pages is at, by where the next begins: (its kind, a value's, its first piece)"""
    end, a, b = struct.unpack_from("<H", v)[0] - base, 0, v[4:]
    while a < 140 and b[a] and a + b[a] < end:
        a += b[a]
    return ("?", "small", "large", "box", "picture", "bar", "bank", "ball", "slot")[b[a + 1] & 15], bool(b[a + 1] & 0x20), not v[3]


def pages(out):
    """[(what it is, images, {why: images}, the images)]"""
    eps, cur, img, prev = [], None, [], None
    for k, c, s in out:
        img.append((k, c, s))
        if k != "end":
            continue
        hits, img, end = img, [], s
        behind = end["clip"] != 0xFF or end["attr"]
        want = end["want"]
        new = end["m"] != 0xFF and prev is not None and end["m"] != prev["m"]
        late = end["pg"] != want or end["st"] != 0
        if cur is None and (new or late) and not behind:
            cur = dict(m=end["m"], n=0, why=collections.Counter(), c0=c, log=[], wants=[])
        if cur is not None:
            asks = [h for h in hits if h[0] == "ask"]
            dones = [h for h in hits if h[0] == "done"]
            if behind:
                why = "clip"
            elif not asks:
                why = "strike" if end["hot"] else "no time"
            else:
                a, z = asks[0][2], (dones or [(0, 0, end)])[-1][2]
                if (a["pg"], a["st"], a["op"], a["y"]) != (z["pg"], z["st"], z["op"], z["y"]):
                    why = "went on"
                elif z["over"] != a["over"] and z["over"]:
                    why = "put off"
                elif a["st"] == 1 and a["half"]:
                    why = "glass, or too dear"
                else:
                    why = "too dear"
            cur["n"] += 1
            cur["why"][why] += 1
            if not cur["wants"] or cur["wants"][-1][0] != want:
                cur["wants"].append([want, 0])
            cur["wants"][-1][1] += 1
            cur["log"].append((why, asks[0][2]["left"] if asks else None, end["hot"], end["st"], end["op"], end["long"]))
            cur["c1"] = c
            if not late and (cur["n"] > 1 or not new):
                if want == cur["m"] or cur["n"] > 1:
                    cur["page"] = want
                    eps.append(cur)
                    cur = None
        prev = end
    return eps


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--busy", action="store_true")
    ap.add_argument("--both", action="store_true")
    ap.add_argument("--secs", type=float, default=60)
    ap.add_argument("--seed", default="21,22")
    ap.add_argument("--machine", default="os8088_xt_vga_sb_pvga1a")
    ap.add_argument("--cost", action="store_true", help="what a piece of a page takes, in counts, by its kind")
    ap.add_argument("--list", type=int, default=6)
    a = ap.parse_args()
    os.chdir(ROOT)
    jobs = [(b, a.secs, int(s), a.machine, a.cost) for b in ((False, True) if a.both else (a.busy,)) for s in a.seed.split(",")]
    with mp.get_context("spawn").Pool(min(len(jobs), 3)) as p:
        got = p.map(play, jobs, chunksize=1)
    if a.cost:
        t = collections.defaultdict(list)
        for _, _, out in got:
            for i, (k, c, st, op) in enumerate(out):
                if k == "time" and st == 1 and i + 1 < len(out):
                    z = out[i + 1:i + 4]
                    if z and z[0][0] == "draw":
                        q = next((q for q in z if q[0] in ("next", "ask")), None)
                        if q:
                            t[z[0][3]].append((q[1] - c) / 4)
                if k == "rows" and i + 1 < len(out) and out[i + 1][0] in ("ask", "next") and out[i + 1][1] - c < 40000:
                    t["rows", False, False].append((out[i + 1][1] - c) / 4)
        for q, v in sorted(t.items()):
            v.sort()
            print(q, len(v), "middle %d, 95%% %d, worst %d" % (v[len(v) // 2], v[int(len(v) * .95)], v[-1]))
        return
    import ffsurfshow as SH
    for busy, seed, out in got:
        eps = [e for e in pages(out) if "clip" not in e["why"]]
        ms = sorted((e["c1"] - e["c0"]) * 1000 / HZ for e in eps)
        tot = sum((e["why"] for e in eps), collections.Counter())
        print("==== %s, seed %d: %d pages came; ms to have one: middle %d, 90%% %d, worst %d; over half a second %d" % (
            "BUSY" if busy else "PLAYED", seed, len(ms), ms[len(ms) // 2], ms[int(len(ms) * .9)], ms[-1], sum(v > 500 for v in ms)))
        one = sorted((e["c1"] - e["c0"]) * 1000 / HZ for e in eps if len(e["wants"]) == 1)
        print("     of %d that were asked for from first to last: middle %d, 90%% %d, worst %d" % (len(one), one[len(one) // 2], one[int(len(one) * .9)], one[-1]))
        print("     their images: " + ", ".join("%s %d" % q for q in tot.most_common()))
        for e in sorted(eps, key=lambda e: -e["n"])[:a.list]:
            print("     %4d ms, %-10s %s" % ((e["c1"] - e["c0"]) * 1000 / HZ, SH.PAGE_ORDER[e["page"]], ", ".join("%s %d" % q for q in e["why"].most_common()) + ("" if len(e["wants"]) < 2 else "; asked for: " + ", ".join("%s %d" % (SH.PAGE_ORDER[w], n) for w, n in e["wants"]))))
            print("          " + " ".join("%s%s%s" % (dict(zip(("went on", "strike", "no time", "put off", "too dear"), "+SNPD")).get(w, "G"), "" if l is None else l, "L" if g else "") for w, l, _, _, _, g in e["log"]))


if __name__ == "__main__":
    main()
