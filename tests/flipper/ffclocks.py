#!/usr/bin/env python3
"""WHERE AN IMAGE'S CLOCKS GO, the same images before and after a change: EIGHT WAYS (or another table) replayed key for key through the real frame.

    python3 tests/flipper/ffclocks.py [vga|cga|herc ...] [--images 1200] [--seed 5] [--mode played,flipping] [--save NAME] [--against NAME] [--top 40] [--span steps] [--within ffe_play]

The keys are the model's own player's, made on the host; "flipping" has a Shift or both down for a tenth every third of a second or so over them. The test build plays them four steps an image, whatever
the clock does, so an image of one build is the same image of another: what differs is what the change took or gave. ffplay.py and ffwhole.py have the game as it is PLAYED, late images' consequences and
all; here a late image is one that would have been. Images with a ball in play alone are counted.
  the parts     every stretch between two of the frame's marks: the mean, the 95th of a hundred. A wait is no work
  the routines  (--top) by a sample every 499 clocks: clocks an image, each routine's own
FF_NOBUILD=1: build/fftest is there already. --save keeps the figures (build/flipper/clocks-*.json), --against prints the difference to them.
"""
import argparse
import bisect
import collections
import json
import multiprocessing as mp
import os
import random
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
HZ, RUN, STEP = 4772727, 40, 499
CAST = (("ffs_t", 2), ("ffov_pic", 7), ("ffov_x", 2), ("ffov_y", 2), ("ffov_mouth", 1), ("ffov_bwant", 13), ("ffov_bshow", 13))
CALLS = {"lo": "a loose thing", "ro": "the rest of one", "mo": "his mouth", "bo": "one who stands, begun"}
MACHINE = {"vga": "os8088_xt_vga_sb_" + os.environ.get("FF_WAITS", "pvga1a"), "cga": "os8088_5150_sb_gla", "herc": "os8088_5150_herc_sb_gla"}
#        a mark of the frame's, and what the stretch from it is
MARK = {"ffe_t_keys": "keys", "ffe_t_step": "steps", "ffe_t_cam": "view", "ffe_t_pose": "poses", "ffo_t_props0": "table: fins", "ffo_t_ov0": "table: who", "ffo_t_ov1": "table: draws, tells",
        "ffo_t_props1": "poses", "ffe_t_rows": "rows", "ffe_t_disp": "display", "ffe_t_comp": "ball made", "ffe_t_mid": None, "ffe_t_mrise": "colours", "ffe_t_snda": "sound, ahead", "ffe_t_dlate": "display late", "ffe_t_dlate1": "rows ahead", "ffe_t_sndo": None,
        "ffe_t_wait": None, "ffe_t_flip": "ball down, poses", "ffe_t_ballw": "colours, end", "ffe_t_end": "end", "ffe_t_out": "sound"}
TAIL = {"ball down, poses", "colours, end", "end", "sound"}   # (behind the flip: the next image's time)
LATER = {"display late", "rows ahead", "sound, ahead"}                       # (what is done in the time that is over)


def keys_of(card, seed, images, flipping):
    """[(the keys, is it an image of play)] of a game that lasts so long."""
    import ffo2
    o = ffo2.otrace()
    for s in range(seed, seed + 60):
        S, r = ffo2.sim_(card, s), random.Random("flip %d" % s)
        P, out, till, nxt = o.ochecks.Auto(S, s, .15, True), [], {1: 0, 2: 0}, 0
        while len(out) < images and S.state != ffo2.OSIM.ST_OVER:
            k, i = [P.keys() for _ in range(4)][-1], len(out)
            if flipping and S.state == ffo2.OSIM.ST_PLAY:
                if i > nxt:
                    nxt = i + r.randint(5, 20)
                    for b in ((1, 2) if r.random() < .2 else (r.choice((1, 2)),)):
                        till[b] = i + r.randint(3, 9)
                k |= sum(b for b, t in till.items() if t > i)
            out.append((k, S.state == ffo2.OSIM.ST_PLAY))
            for _ in range(4):
                S.step(k)
        if len(out) == images:
            return s, out
    raise SystemExit("no game of %d images" % images)


def replay(q):
    card, mode, seed, images = q
    import ffo2
    import ffsurf
    ffo2.build()
    seed, script = keys_of(card, seed, images, mode == "flipping")
    ffo2.MACHINE[card] = MACHINE[card]
    with ffo2.boot(card) as ui:
        g = ffo2.Game(ui, card)
        g.start()
        m = g.m
        g.setting("Digit1", ffsurf.A["FFS_RATE2"], False)
        ffo2.begin(g, seed)
        m.bp_exec()
        m.write(g.eat("ffow_z0"), bytes(g.e["ffow_z1"] - g.e["ffow_z0"]))
        m.write(g.eat("ffow_m"), b"\xff"), m.write(g.eat("ffow_then"), b"\xff"), m.write(g.eat("ffe_in"), b"\0")
        at = {g.eat("..@" + n): n for n in MARK if "..@" + n in g.e}
        m.pause()
        end = g.eat("..@ffe_t_end")
        cast = [[g.eat(n), k] for n, k in CAST] if "ffov_pic" in g.e else []
        calls = {g.eat("..@ffo_t_%s%d" % (n, k)): (n, k) for n in CALLS for k in (0, 1) if "..@ffo_t_%s%d" % (n, k) in g.e}      # (EIGHT WAYS' drawn cast: what each asking took, and the time there was)
        m.breakpoints([dict(type="exec", addr=a, log=True, **({"peek": [[g.eat("ffe_ti"), 2], [g.eat("ffe_miss"), 2], [g.eat("ffe_cam"), 2], [g.eat("ffe_long"), 1]] + cast} if a == end else {})) for a in at] + [dict(type="exec", addr=a, log=True, peek=[[g.eat("ffov_left"), 2], [g.eat("ffe_hot"), 1], [g.eat("ffe_posed"), 1]]) for a in calls])
        hits, samples = [], []
        for i in range(0, images, RUN):
            part = [k for k, _ in script[i:i + RUN]]
            m.write(g.eat("ffe_tin"), bytes(part)), m.write(g.eat("ffe_tn"), struct.pack("<H", len(part))), m.write(g.eat("ffe_ti"), b"\0\0")
            n0 = len(hits)
            m.write(g.eat("ffe_tgo"), b"\3")
            while m.read(g.eat("ffe_tgo"), 1)[0] != 4:
                r = m.advance(cycles=HZ // 30, exact=True, sample=STEP)
                samples += r.get("samples", ())
                b = m.cmd(cmd="bplog")
                assert not b.get("dropped"), "the log ran over"
                hits += [(h[0], h[1], h[2] if len(h) > 2 else "", i // RUN) for h in b["hits"]]
        m.breakpoints([])
        maps, fine = [], []
        for base, t, who in ((g.ebase, g.e, ""), (g.vbase, g.v, "m:"), (g.base, g.s, "s:")):
            v = sorted((a, k) for k, a in t.items() if not k.startswith("..@") and "." not in k)
            maps.append((base, [a for a, _ in v], [who + k for _, k in v]))
            v = sorted((a, k) for k, a in t.items() if not k.startswith("..@"))
            fine.append((base, [a for a, _ in v], [who + k for _, k in v]))
    # --- the images: from one look at the keys to the next, of one run each; the first of a run stands behind a hold
    im, cur = [], None
    for a, c, peek, run in hits:
        if a in calls:
            if cur:
                cur.setdefault("calls", []).append([*calls[a], c, *struct.unpack("<HBB", bytes.fromhex(peek))])
            continue
        n = at[a]
        if n == "ffe_t_keys":
            if cur:
                cur["over"] = c
                im.append(cur)
            cur = dict(run=run, at=c, marks=[])
        if cur:
            cur["marks"].append((n, c))
            if peek:
                cur["peek"] = struct.unpack("<HHHB", bytes.fromhex(peek)[:7])
                cur["cast"] = bytes.fromhex(peek)[7:]
    out, k = [], collections.Counter()
    for v in im:
        if "peek" not in v or "ffe_t_step" not in dict(v["marks"]):
            continue
        i = v["run"] * RUN + k[v["run"]]
        k[v["run"]] += 1
        if i < images and i % RUN and script[i][1]:
            v["i"] = i
            out.append(v)
    samples.sort()
    ts, spans, inside, got = [s[0] for s in samples], [], {}, {}

    def name(a, maps=maps):
        for base, v, who in maps:
            if base <= a < base + 0x10000 and v[0] <= a - base <= v[-1] + 4096:
                return who[bisect.bisect_right(v, a - base) - 1]
        return "(the kernel)" if a < 0x18000 else "(code of a picture)"
    for v in out:
        p, q = collections.Counter(), v["marks"] + [("", v["over"])]
        for (n, c), (_, d) in zip(q, q[1:]):
            what = MARK[n]
            if what is None:
                continue
            p[what] += d - c
            for s in samples[bisect.bisect_left(ts, c):bisect.bisect_left(ts, d)]:
                r = name(s[1], fine)
                got.setdefault((what, v["i"]), collections.Counter())[r] += STEP
                inside.setdefault(what, collections.Counter())[r] += STEP
        spans.append(dict(p, i=v["i"], cam=v["peek"][2], long=v["peek"][3], cast=v.get("cast", b"").hex(), calls=[[p[0], q[2] - p[2], *p[3:]] for p, q in zip(v.get("calls", []), v.get("calls", [])[1:]) if p[1] == 0 and q[1] == 1]))
    N, dear = len(out), {}
    for what in inside:                           # (...and in the tenth of the images it takes longest in)
        most = sorted(spans, key=lambda s: -s.get(what, 0))[:N // 10]
        dear[what] = {k: v / len(most) for k, v in sum((got.get((what, s["i"]), collections.Counter()) for s in most), collections.Counter()).items()}
    # --- WHAT RAN OVER in each late image: the stretch that the second rise fell in, or "the work" when all of it was behind that
    ran, was, lim = collections.Counter(), None, IMAGE[card] - 600
    for u, v in zip(im, im[1:]):
        f, g = dict(u["marks"]).get("ffe_t_flip"), dict(v["marks"]).get("ffe_t_flip")
        if "i" in v and f and g and g - f > 1.25 * IMAGE[card]:
            q = [(n, c - f) for n, c in v["marks"] if n in ("ffe_t_mid", "ffe_t_mrise", "ffe_t_snda", "ffe_t_dlate", "ffe_t_dlate1", "ffe_t_sndo", "ffe_t_wait")]
            ran["the work" if not q or q[0][1] > lim else next(("%s %+dk" % (n[6:], round((d - lim) / 1000)) for (n, c), (_, d) in zip(q, q[1:] + [("", g - f)]) if d > lim), "?")] += 1
    miss = (out[-1]["peek"][1] - out[0]["peek"][1]) & 0xFFFF
    return dict(card=card, mode=mode, seed=seed, n=N, miss=miss, ran=dict(ran), spans=spans, inside={w: {k: v / N for k, v in c.items()} for w, c in inside.items()}, dear=dear,
                each={"%d %s" % (i, w): c for (w, i), c in got.items() if sum(c.values()) > 25000 and w not in LATER})


def parts(r):
    """{a part: [its clocks in every image]}, and the whole."""
    names = [n for n in dict.fromkeys(v for v in MARK.values() if v) if any(n in s for s in r["spans"])]
    t = {n: [s.get(n, 0) for s in r["spans"]] for n in names}
    t["ALL, but what is over's"] = [sum(s.get(n, 0) for n in names if n not in LATER) for s in r["spans"]]
    return t


def whole(r):
    """{an image: its clocks from flip to flip}: what stands behind the flip before it, and its own work up to its own. That is what has to fit IMAGE."""
    sp = {s["i"]: s for s in r["spans"]}
    own = [k for k in dict.fromkeys(k for s in r["spans"] for k in s) if k not in ("i", "cam", "long", "calls", "cast") and k not in LATER]
    return {i: {k: (sp[i - 1] if k in TAIL else s).get(k, 0) for k in own} for i, s in sp.items() if i - 1 in sp}


def by_routine(c, fine):
    out = collections.Counter()
    for k, v in c.items():
        out[k if fine else k.split(".")[0]] += v
    return out


def pc(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(len(v) * q))]


IMAGE = dict(vga=136200, cga=159300, herc=187700)       # two refreshes: over it an image is late
NEAR = [.92, .955, 1]


def over(b, card):
    v = [sum(q.values()) for q in b.values()]
    return "%d / %d / %d" % tuple(sum(x > n * IMAGE[card] for x in v) for n in NEAR)


def say(rs, old, top, span, within=(), of_dear=False, fine=False, each=()):
    for r in rs:
        t, w = parts(r), old and next((o for o in old if (o["card"], o["mode"], o["seed"]) == (r["card"], r["mode"], r["seed"])), None)
        u = w and parts(w)
        print("==== %s, %s (seed %d): %d images of play; %d late" % (r["card"], r["mode"], r["seed"], r["n"], r["miss"]) + (" (%d before)" % w["miss"] if w else ""))
        print("  late, by what ran over the second rise: " + ", ".join("%s %d" % q for q in sorted(r.get("ran", {}).items(), key=lambda q: -q[1])))
        for n, v in t.items():
            print("  %-24s mean %6.2fk  95%% %6.1fk%s" % (n, sum(v) / len(v) / 1000, pc(v, .95) / 1000, "   before %6.2fk %6.1fk: %+.2fk" % (
                sum(u[n]) / len(u[n]) / 1000, pc(u[n], .95) / 1000, (sum(v) / len(v) - sum(u[n]) / len(u[n])) / 1000) if u and n in u else ""))
        b, lim = whole(r), " / ".join("%dk" % round(n * IMAGE[r["card"]] / 1000) for n in NEAR)
        if w:                                     # (the dear ones of EITHER, so that chance picks none for one side)
            a = whole(w)
            both = [i for i in a if i in b]
            dear = [i for i in both if max(sum(a[i].values()), sum(b[i].values())) > NEAR[0] * IMAGE[r["card"]]]
            d = [sum(b[i].values()) - sum(a[i].values()) for i in dear]
            print("  FLIP TO FLIP, over %s: %s, before %s; the %d over the first in either: %+.2fk" % (lim, over(b, r["card"]), over(a, r["card"]), len(dear), sum(d) / max(1, len(d)) / 1000))
            print("    " + "; ".join("%s %+.2f" % (k, v / 1000) for k, v in sorted(((k, sum(b[i].get(k, 0) - a[i].get(k, 0) for i in dear) / max(1, len(dear))) for k in t if k in next(iter(b.values()))), key=lambda q: q[1])))
        else:
            v = sorted(sum(q.values()) for q in b.values())
            print("  FLIP TO FLIP, over %s: %s of %d; mean %.1fk, 95%% %.1fk" % (lim, over(b, r["card"]), len(v), sum(v) / len(v) / 1000, pc(v, .95) / 1000))
        c, d = ({}, {})
        if span:
            c, d = (by_routine((q or {}).get("dear" if of_dear else "inside", {}).get(span, {}), fine) for q in (r, w))
        else:
            c, d = (by_routine(sum((collections.Counter(v) for v in (q or {}).get("inside", {}).values()), collections.Counter()), fine) for q in (r, w))
        if top:
            print("  " + "; ".join("%s %d%s" % (k, v, " (%+d)" % (v - d.get(k, 0)) if w else "") for k, v in sorted(c.items(), key=lambda q: -q[1])[:top]))

        for k in each:                            # ("display 832": one image's)
            q, i = k.rsplit(" ", 1)
            print("  %s, image %s: %s" % (q, i, "; ".join("%s %d" % (n, v) for n, v in sorted(r["each"].get("%s %s" % (i, q), {}).items(), key=lambda q: -q[1])[:28])))
        for q in within:                          # (a routine by its own local labels)
            c, d = ({k: v for k, v in sum((collections.Counter(v) for v in (o or {}).get("inside", {}).values()), collections.Counter()).items() if k.split(":")[-1].split(".")[0] == q} for o in (r, w))
            print("  %s: " % q + "; ".join("%s %d%s" % (k.split(":")[-1][len(q):] or "(its head)", v, " (%+d)" % (v - d.get(k, 0)) if w else "") for k, v in sorted(c.items(), key=lambda q: -q[1])[:30]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["vga", "cga", "herc"])
    ap.add_argument("--images", type=int, default=1200)
    ap.add_argument("--seed", default="5", help="one, or several with commas: each a game of its own")
    ap.add_argument("--mode", default="played,flipping")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--top", type=int, default=0)
    ap.add_argument("--span")
    ap.add_argument("--each", action="append", default=[], metavar="PART IMAGE", help="what one image did in a part it was more than 25k clocks in")
    ap.add_argument("--fine", action="store_true", help="by the routines' own local labels")
    ap.add_argument("--dear", action="store_true", help="--span's routines, in the tenth of the images it takes longest in")
    ap.add_argument("--within", action="append", default=[], metavar="ROUTINE")
    ap.add_argument("--save")
    ap.add_argument("--against")
    ap.add_argument("--read", help="...the figures kept under this name, and no replay")
    a = ap.parse_args()
    os.chdir(ROOT)
    keep = ROOT / "build/flipper"
    get = lambda n: [json.loads(p.read_text()) for p in sorted(keep.glob("clocks-%s-[0-9]*-*.json" % n)) if p.stem.split("-")[-2] in a.cards and p.stem.split("-")[-1] in a.mode.split(",")]      # noqa: E731
    if a.read:
        rs = get(a.read)
    else:
        import ffo2
        ffo2.build()
        os.environ["FF_NOBUILD"] = "1"
        with mp.get_context("spawn").Pool(a.jobs, maxtasksperchild=1) as p:
            rs = p.map(replay, [(c, m, int(s), a.images) for c in a.cards for m in a.mode.split(",") for s in a.seed.split(",")], 1)
    keep.mkdir(parents=True, exist_ok=True)
    for r in rs if a.save else ():
        (keep / ("clocks-%s-%d-%s-%s.json" % (a.save, r["seed"], r["card"], r["mode"]))).write_text(json.dumps(r))
    say(rs, get(a.against) if a.against else None, a.top, a.span, a.within, a.dear, a.fine, a.each)
    return 0


if __name__ == "__main__":
    sys.exit(main())
