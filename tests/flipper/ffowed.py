#!/usr/bin/env python3
"""Floppy Flipper: A SHIFT LET GO STAYS UP, however many steps are owed (FLIPPER-SPEC 118.18).

    python3 tests/flipper/ffowed.py [eh|k640|esc ...] [--card vga|cga|herc]

A step an image had no time for is taken in a later one, with the keys it was owed with. The engine that ships, a Shift
held, eight steps owed as a strike that lasts leaves them, and the Shift let go: every step's keys are read as the
model gets them, until nothing is owed. They must be the held steps' and then the others', with no step that hears the Shift go
down again. Before 118.18 an image took three that were owed and then its own, with more still owed: the
model heard the key go down in each of the next two images, and the flippers fluttered.
"""
import argparse
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
import fffeel              # noqa: E402
import os88ui              # noqa: E402

OWED = 8
TICK = 4772727 // 60


def run(table, card):
    import ffe1
    import ffe10
    img = fffeel.table_of(table, Path(os.environ.get("FF_BUILD") or ROOT / "build"))[0]
    machine, ok = fffeel.BIG.get(table, ffe1.MACHINE)[card], True
    with os88ui.boot("build/os8088-%d.img" % (720 if "herc_720" in machine else 360), apps=str(img), machine=machine, quick=True) as ui:
        g = ffe10.launch(ui, card)
        m = g.m
        m.bp_exec()
        for _ in range(40):
            m.advance(cycles=TICK * 20)
            if not m.read(g.eat("ffe_attr"), 1)[0]:
                break
            m.key("Enter")
        m.advance(cycles=TICK * 60)
        out, step = g.eat("..@ffe_t_out"), g.eat("..@ffe_t_phys1")

        def stop(*a):
            m.bp_exec(*a)
            m.run()
            assert m.wait_stop(60) == "breakpoint", "the engine never came by"
            r = m.regs()
            return r["cs"] * 16 + r["ip"]
        for key, bit in (("ShiftLeft", 1), ("ShiftRight", 2)):
            for _ in range(12):
                stop(out)
            assert not m.read(g.eat("ffe_owe"), 1)[0] and not m.read(g.eat("ffe_in"), 1)[0] & 3, "steps are owed, or a Shift is down, before the check began"
            m.key(key, down=True, up=False)
            for _ in range(4):
                stop(out)
            assert m.read(g.eat("ffe_in"), 1)[0] & 3 == bit, "the Shift was not heard"
            n = 4 if "ffe_ql" in g.e else 2
            m.write(g.eat("ffe_okeys"), struct.pack("<H", 0x5555 * bit)[:2] + bytes(n - 2))
            m.write(g.eat("ffe_owe"), bytes([OWED]))
            m.key(key, down=False, up=True)
            seen, cuts = [], []
            for _ in range(200):
                if stop(step, out) == step:
                    seen.append(m.read(g.eat("ffs_keys"), 1)[0] & 3)
                    continue
                cuts.append(len(seen))
                if not m.read(g.eat("ffe_owe"), 1)[0] and len(cuts) > 3:
                    break
            text = " | ".join("".join(map(str, seen[a:b])) for a, b in zip([0] + cuts, cuts))
            again = sum(a == 0 and b > 0 for a, b in zip(seen, seen[1:]))
            held = sum(v == bit for v in seen)
            good = not again and held >= OWED and seen[-1] == 0
            ok &= good
            print("  %-5s %s, let go with %d steps owed: %s   %s" % (table, key, OWED, text, "right" if good else
                                                                     "THE MODEL HEARS IT GO DOWN AGAIN %d TIMES" % again if again else "NOT THE STEPS IT WAS HELD FOR (%d)" % held))
        m.bp_exec()
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tables", nargs="*", default=["eh"])
    ap.add_argument("--card", default="vga", choices=("vga", "cga", "herc"))
    a = ap.parse_args()
    good = [run(t, a.card) for t in a.tables]
    print("ok" if all(good) else "FAILED")
    sys.exit(0 if all(good) else 1)
