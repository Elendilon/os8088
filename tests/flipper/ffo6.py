#!/usr/bin/env python3
"""EIGHT WAYS' CAST against its rule (FLIPPER-SPEC 120.16): who looks how and what goes about where, image by image, over ffo3.py's long game.

    python3 tests/flipper/ffo6.py [vga|cga|herc ...] [--images N]
    ... --break face | gull | peek | feel       # one thing of the guest's wrong on purpose, to see it fail

docs/plans/floppy-flipper/surf/ocast.py is the rule, over surf/model/osim.py. The same keys and stages go through both, and the rule is told the guest's own view, which decides
when his head comes up. An image the guest calls long asks nothing of the cast, and the rule is then not asked either. At every image, exactly: each box's pose; each loose thing's
picture and place; the lines the waves lift the view by; the mood and what is left of it; the lamps. What of it is on the GLASS is ffo1.py --story's. FF_NOBUILD=1: build/fftest is there already.
"""
import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
import ffo2                # noqa: E402
import ffo3                # noqa: E402
import ffsurf              # noqa: E402

o, SH = ffo2.OSIM, ffo3.SH
OC = SH.module("ocast", "ocast.py")
NB, NG = len(OC.BOXES), len(OC.SLOTS)


def stages(rate, own=ffo3.stages):
    """ffo3.py's, and what its game never meets of the cast: a big wave ridden to the left, and the last of what a gull let go."""
    out = own(rate)

    def go(secs, x, line, **f):
        out.insert(-1, (secs, lambda S: dict(ffo3.CALM, air=S.K["AIR"], loose=(x * 256, int(line * 307.2), 0, 0), **f), ffo3.NEVER))
    go(5.6, 244, 306, side=-1, setn=2, set_t=1)
    go(7, 60, 330, side=1, splat_t=64)
    return out


ffo3.stages = stages


def begin(q, C):
    """What a new game's hook does for the cast (ffoc_new), which the test build's reset leaves."""
    e = q.g.e
    q.put("ffoc_z0", bytes(e["ffoc_z1"] - e["ffoc_z0"]))
    q.put("ffo_back", b"\1")
    q.put("ffoc_was", struct.pack("<H", C.S.t & 0xFFFF))
    q.put("ffo_tall", b"\1")


def guest(q):
    """-> (the rule's form of what the guest has, or None: this image asked nothing of the cast)"""
    e, m = q.g.e, q.m
    a = e["ffoc_was"]
    b = m.read(q.g.ebase + a, e["ffoc_z1"] - a)
    at = lambda n: b[e[n] - a:]                    # noqa: E731
    if struct.unpack_from("<H", b)[0] != q.w("ffs_t")[0]:
        return None
    out = {n: ps[at("ffo_ps")[i]] for i, (n, ps) in enumerate(OC.POSES.items())}
    t = struct.unpack("<%dh" % (3 * NG + 1), m.read(q.g.eat("ffo_tgo"), 6 * NG + 2))
    out["go"] = [None if t[i] & 255 == 255 else (OC.GOES[s][t[i] & 255], t[NG + i], t[2 * NG + i]) for i, s in enumerate(OC.SLOTS)]
    out["lift"] = t[3 * NG]
    left = struct.unpack_from("<H", at("ffo_tm"), 2 * OC.TIMERS.index("FEEL"))[0]
    out["feel"] = (OC.FEELS[at("ffo_feel")[0]] if left else "none", left)
    return out


def spoil(q, broken):
    g, m = q.g, q.m
    if broken == "face":                           # he looks up where he should look left
        a = g.eat("ffoc_face")
        b = m.read(a, 260)
        m.write(a + b.index(bytes(range(3, 6)) + b"\0\1\2"), b"\1")
    elif broken == "gull":                         # a wing beat out of step
        a = g.eat("ffo_goes")
        m.write(a + m.read(a, 60).index(b"\x24\3\x3C\3") + 1, b"\1")
    elif broken == "peek":                         # he looks under the board after longer in the deep
        a = g.eat("ffoc_under")
        m.write(a + m.read(a, 260).index(b"\x80\x3E" + struct.pack("<H", g.e["ffo_deep"]) + b"\x11") + 4, b"\x40")
    elif broken == "feel":                         # a blush a tenth short
        a = g.eat("ffoc_event")
        m.write(a + m.read(a, 120).index(bytes([1, 31])) + 1, b"\x1E")


def play(card, images=0, broken=None):
    script, r = ffo3.story(card), ffo3.Rule(card)
    script = script[:images or len(script)]
    C, met, bad, asked, parted = OC.Cast(o, r.S), {}, {}, 0, 0
    with ffo2.boot(card) as ui:
        q = ffo3.Rig(ui, card)
        m = q.m
        begin(q, C)
        spoil(q, broken)
        q.put("ffe_tin", bytes([script[0][0]] * 2)); q.put("ffe_tgo", b"\3")
        m.bp_exec(q.heard); m.run()
        assert m.wait_stop(60) == "breakpoint"
        begin(q, C)
        for i, (keys, f) in enumerate(script):
            if f:
                r.stage(f)
                q.stage(f)
            for _ in range(ffo3.PER):
                r.S.step(keys)
                C.step()
            q.image(keys)
            if q.state() != ffo3.kept(r.S):
                parted = i + 1
                print("     THE GAMES PART at image %d (staged: %s)" % (i, f is not None))
                break
            got = guest(q)
            if got is None:
                continue
            asked += 1
            cam = q.w("ffe_cam")[0]
            want = C.image(cam * 41943 >> 16 if card == "herc" else cam)
            for k, v in want.items():
                for n, a, b in [(OC.SLOTS[j], x, y) for j, (x, y) in enumerate(zip(v, got[k]))] if k == "go" else [(k, v, got[k])]:
                    p = a[0] if isinstance(a, tuple) else (a > 0) - (a < 0) if isinstance(a, int) else a
                    met[n, p] = met.get((n, p), 0) + 1
                    if a != b:
                        bad.setdefault(n, []).append((i, a, b))
            lamps = tuple(m.read(q.g.eat("ffo_lm"), 4)) if card == "vga" else None
            if lamps:
                w = OC.lamps(r.S, q.w("ffo_sec")[0], q.w("ffo_two")[0])
                if w != lamps and q.w("ffo_age", "B")[0] == 0:
                    bad.setdefault("the lamps", []).append((i, w, lamps))
            if broken and bad:
                break
        m.bp_exec()
    want = {(b, p) for b, ps in OC.POSES.items() for p in ps} | {(b, p) for b in OC.SLOTS for p in OC.GOES[b]} | {("feel", f) for f in OC.FEELS} | {("lift", v) for v in (-1, 0, 1)}
    want -= {(b, p) for b, p in want if b in ("GULL1", "GULL2") and "thief" in p}      # (the first of them is the thief, in every stage that has one)
    miss = sorted("%s %s" % w for w in want - set(met))
    print("==== %s: %d images of one game, the cast asked in %d of them (the rest were long); %d of %d poses, pictures and moods met%s" % (
        card, len(script), asked, len(want & set(met)), len(want), "; not: " + ", ".join(miss) if miss else ""))
    for n, v in bad.items():
        print("     %s: %d images not the rule's (image, the rule's, the guest's): %s" % (n, len(v), v[:4]))
    return not parted and not bad and (images or len(miss) <= (2 if card == "vga" else 10))      # (which way he swims as he is struck is another on each card; and a small one asks in fewer images: 124.6)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["vga", "cga", "herc"])
    ap.add_argument("--images", type=int, default=0)
    ap.add_argument("--break", dest="broken", choices=("face", "gull", "peek", "feel"))
    a = ap.parse_args()
    ffo2.build()
    ok = all([play(c, a.images, a.broken) for c in a.cards])
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
