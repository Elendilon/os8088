#!/usr/bin/env python3
"""Floppy Flipper: A BALL HELD IN A CRADLE IS DRAWN STILL (FLIPPER-SPEC 118.17).

    python3 tests/flipper/ffstay.py [vga|cga|herc ...] [--table esc|eh|k640] [--flipper right] [--turbo] [--spoil]

A ball lying on a held flipper does not lie still in the model. On ESCAPEMENT's right flipper it
rests in a cycle of four steps, a hundredth of a unit ACROSS a unit's line; on 640K's it rocks
over half a unit. An image of four steps shows the same part of that every time; an image of
another number shows another, and the engine used to draw it: the pole turned a unit, and (a
long image turns no pole) often not back, so the ball was seen to change frame where it lay -
the owner's "one position frame flicker", 2026-12-26.

The shipped engine, the ball put over a raised flipper and left to lie, then image by image:

  a step owed   half refresh, a step written into [ffe_owe] before every third image: images of
                five steps (what a late frame, a strike put off or Turbo's fifth step does)
  every refresh an image of two steps: each shows the other half of the cycle
  let go        the key up: the ball rolls off

Held: THE TEST MUST HAVE MOVED THE PHASE - the model's ball on both sides of a unit's line among the
images, or nothing is proved and the row fails - and the place the ball is drawn from, its
centre, its frame and its pole are the same in every image, each one marked as stayed. Let go:
the ball is never drawn a unit or more from the model's place, it is drawn from new places
and its pole turns.

--turbo (640K): no step is written; Turbo's five steps a frame move the phase by themselves.
--spoil: the rule taken out of the running engine (one jump): the row must fail.
"""
import argparse
import math
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
import os88ui              # noqa: E402
import fffeel              # noqa: E402

DISK = {"eh": "event360.img", "k640": "640k-360.img", "esc": "escap360.img"}       # the release disks
NEAR = 255                                                                           # 1/256 unit: under a unit


def run(card, table, flipper, turbo, spoil, images):
    import ffe1
    import ffe10
    B = Path(os.environ.get("FF_BUILD") or ROOT / "build")
    _, fl, _, A = fffeel.table_of(table, B)
    bad = []
    with os88ui.boot("build/os8088-360.img", apps=str(B / DISK[table]), machine=ffe1.MACHINE[card], quick=True) as ui:
        g = ffe10.launch(ui, card)
        m = g.m
        m.bp_exec(g.eat("..@ffe_t_out"))
        rd = lambda n, k: struct.unpack("<" + k, m.read(g.eat(n), struct.calcsize("<" + k)))      # noqa: E731
        byte = lambda n: m.read(g.eat(n), 1)[0]                                                   # noqa: E731

        def frame():
            m.run()
            assert m.wait_stop(120) == "breakpoint", "the frame never ended"

        def rate(every):
            s = byte("ffe_set")
            m.write(g.eat("ffe_set"), bytes([s | A["FFS_RATE2"] if every else s & ~A["FFS_RATE2"]]))
        for _ in range(8):
            frame()
        m.key("Enter")
        for _ in range(90):
            frame()
        rate(False)
        if turbo:
            m.write(g.eat("ffs_cards"), struct.pack("<5H", 3, 3, 3, 3, 3))
            m.write(g.eat("ffp_tleft"), struct.pack("<2H", 1, 1))
        for _ in range(20):
            frame()

        def dress():
            if turbo:                            # (Turbo on and cool, whatever the play has made of it)
                m.write(g.eat("ffs_turbo"), struct.pack("<H", 1))
                m.write(g.eat("ffs_heat"), b"\0\0")
                m.write(g.eat("ffq") + A["FFQ_STEPS"], struct.pack("<H", 5))
        # --- the cradle: the key down, the flipper up, the ball put over it and left to lie -------------
        i = next(j for j, f in enumerate(fl) if f["name"] == flipper)
        f = fl[i]
        key = "ShiftLeft" if f["key"] == "L" else "ShiftRight"
        m.write(g.eat("ffs_state"), b"\0\0")
        m.write(g.eat("ffs_level"), b"\0\0")
        m.key(key, down=True, up=False)
        for _ in range(40):
            frame()
            if rd("ffs_fp", "4H")[i] == f["swing"]:
                break
        ang = (f["rest"] + f["dir"] * f["swing"]) * 2 * math.pi / 1024
        x = f["px"] / 256 + math.cos(ang) * .5 * f["len"] / 256
        y = f["py"] / 256 + math.sin(ang) * .5 * f["len"] / 256 - 22
        m.write(g.eat("ffs_x"), struct.pack("<iihh", round(x) * 256, round(y) * 256, 0, 0))
        m.write(g.eat("ffs_fside"), bytes(8))
        for k in ("ffp_fsz", "ffk_band"):
            if k in g.e:
                m.write(g.eat(k), b"\0")
        lie = []
        for _ in range(240):
            dress()
            frame()
            lie = (lie + [rd("ffs_x", "ii")])[-40:]
        if rd("ffs_state", "H")[0] or max(abs(a - b) for p in lie for a, b in zip(p, lie[0])) > NEAR:
            print("==== %s %s: NO CRADLE: the ball put over the %s flipper does not lie (%s, state %d)" % (
                card, table, flipper, [tuple(v / 256 for v in p) for p in lie[-3:]], rd("ffs_state", "H")[0]))
            return False
        if spoil:                                # THE RULE OUT: every ball that is drawn "moved"
            at = g.eat("..@ffe_t_stay")
            assert m.read(at, 1) == b"\x77", "..@ffe_t_stay is not on the rule's first jump"
            m.write(at, b"\xEB")
        m.bp_exec(g.eat("..@ffe_t_end"))        # (from here an IMAGE: two a frame at every refresh)

        def image(owe=0):
            dress()
            if owe:
                m.write(g.eat("ffe_owe"), bytes([byte("ffe_owe") + owe]))
            frame()
            return dict(model=rd("ffs_x", "ii"), at=rd("ffe_x", "ii"), centre=rd("ffe_bcx", "HH"), frame=rd("ffe_bfr", "H")[0],
                        pole=rd("ffe_px", "hhh"), stay=byte("ffe_stay"), steps=byte("ffe_sn"), hide=byte("ffe_hide"))

        def held(name, n, owe, every):
            rate(every)
            for _ in range(6):
                image()
            rows = [image(owe if k % 3 == 2 else 0) for k in range(n)]
            units = {tuple(v >> 8 for v in r["model"]) for r in rows}
            steps = sorted({r["steps"] for r in rows})
            drawn = {(r["at"], r["centre"], r["frame"], r["pole"]) for r in rows}
            moved = sum(a["centre"] != b["centre"] or a["frame"] != b["frame"] for a, b in zip(rows, rows[1:]))
            poled = sum(a["pole"] != b["pole"] for a, b in zip(rows, rows[1:]))
            ok = True
            if len(units) < 2:
                ok = False
                bad.append("%s: the model's ball was never on the other side of a unit's line (images of %s steps): nothing is proved" % (name, steps))
            if len(drawn) != 1:
                ok = False
                bad.append("%s: the ball did not stand: its centre or frame changed in %d images of %d, its pole turned in %d; frames %s" % (
                    name, moved, n, poled, sorted({r["frame"] for r in rows})))
            if not all(r["stay"] for r in rows):
                ok = False
                bad.append("%s: %d images of %d were not marked as stayed" % (name, sum(not r["stay"] for r in rows), n))
            print("     %-14s %d images of %s steps, the model's ball in %d units: the drawn ball %s" % (
                name, n, steps, len(units), "stood" if ok else "DID NOT STAND"))
        held("a step owed" if not turbo else "Turbo's steps", images, 0 if turbo else 1, False)
        held("every refresh", images, 0, True)
        # --- let go: it rolls, and is drawn where it is --------------------------------------------------
        rate(False)
        m.key(key, down=False, up=True)
        rows = [image() for _ in range(50)]
        seen = [r for r in rows if not r["hide"]]
        far = [r for r in seen if max(abs(a - b) for a, b in zip(r["model"], r["at"])) > NEAR]
        places, poles = len({r["at"] for r in seen}), len({r["pole"] for r in seen})
        if far:
            bad.append("let go: the ball drawn a unit or more from its place in %d images of %d" % (len(far), len(seen)))
        if places < 5 or poles < 3:
            bad.append("let go: the ball drawn from %d places with %d poles in %d images: it does not roll" % (places, poles, len(seen)))
        print("     %-14s %d images in view: drawn from %d places, %d poles, never a unit from the model's" % ("let go", len(seen), places, poles)
              if not far else "     let go         WRONG")
        m.bp_exec()
        m.run()
        m.key("Escape")
    for s in bad:
        print("     WRONG  " + s)
    print("==== %s %s, the %s flipper%s: %s" % (card, table, flipper, ", the rule taken out" if spoil else "",
                                             "a ball held in a cradle is drawn still" if not bad else "%d THINGS WRONG" % len(bad)))
    return not bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cards", nargs="*", default=["vga"])
    ap.add_argument("--table", choices=tuple(DISK), default="esc")
    ap.add_argument("--flipper", default="right")
    ap.add_argument("--turbo", action="store_true", help="640K: Turbo's five steps a frame move the phase; no step is written")
    ap.add_argument("--spoil", action="store_true", help="the rule taken out of the running engine: the row must fail")
    ap.add_argument("--images", type=int, default=120, help="images held, a part")
    z = ap.parse_args()
    sys.exit(0 if all([run(c, z.table, z.flipper, z.turbo, z.spoil, z.images) for c in z.cards]) else 1)
