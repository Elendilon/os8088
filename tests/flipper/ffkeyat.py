#!/usr/bin/env python3
"""Floppy Flipper: A FLIPPER'S KEY IS THE FRAME'S IT CAME IN (FLIPPER-SPEC 118.6, 118.15).

    python3 tests/flipper/ffkeyat.py [vga|cga|herc ...] [--table eh|k640 ...]

The shipped engine, both tables, the ball lying on the flipper. A key goes down with the game
STOPPED at a place of the frame, and the frame it belongs to is read at its end (the spine's
mark behind FFE_FRAME): the engine was handed the key there, and the flipper has left its rest
when that frame took a step.

  at the frame's top, and 120 and 250     THAT frame: the map used to be copied 120 to 670 clocks
  clocks into it                          from the top, and the frame asks whether a key moved
                                          440 clocks in, behind ff_place
  in the engine's frame, behind it        the next frame that begins
  (before the sound), behind the sound

Both Shifts (the interrupt's latch) and Z and M (the map). 118.6 asked whether a key moved AT the
top: a key whose interrupt came in the clocks after it waited a frame it had not waited, and no
row could see it - fffeel.py counts the answer from the frame the key is seen in, fftap.py asks
for a flip within four frames. Exit status 1 when a key is a frame late.
"""
import argparse
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
import os88ui              # noqa: E402

INTO = (0, 120, 250)       # clocks from the frame's top a key goes down at, and is that frame's
NAMES = {"eh": "Event Horizon", "k640": "640K"}


def run(card, table):
    import fffeel
    import ffe1
    import ffe10
    img, fl, ball_r, A = fffeel.table_of(table, Path(os.environ.get("FF_BUILD") or ROOT / "build"))
    late, tried, stepped = [], 0, 0
    with os88ui.boot("build/os8088-360.img", apps=str(img), machine=ffe1.MACHINE[card], quick=True) as ui:
        g = ffe10.launch(ui, card)
        m = g.m
        end, top, heard = g.eat("..@ffe_t_end"), g.at("..@ff_t_frame"), g.at("..@ff_t_heard")
        byte = lambda n: m.read(g.eat(n), 1)[0]                                       # noqa: E731
        word = lambda n: g.word(g.eat(n))                                             # noqa: E731
        at = lambda i: struct.unpack("<H", m.read(g.eat("ffs_fp") + 2 * i, 2))[0]     # noqa: E731

        def to(a):
            m.bp_exec(a)
            m.run()
            assert m.wait_stop(120) == "breakpoint", "the game never came to %05x" % a
        for _ in range(8):
            to(end)
        m.key("Enter")
        for _ in range(90):
            to(end)
        lay = {}
        for name, which, key, x, y, vx, vy in fffeel.spots(fl, ball_r):
            if name == "lying" and key not in lay:
                lay[key] = (x, y, next(i for i, f in enumerate(fl) if f["name"] == which))

        def ready(side):
            """The ball lying on the flipper, the flipper at its rest and no key the engine's: frames until it is so."""
            x, y, i = lay[side]
            for n in range(60):
                m.write(g.eat("ffs_state"), b"\0\0")
                m.write(g.eat("ffs_level"), b"\0\0")
                m.write(g.eat("ffs_x"), struct.pack("<iihh", x * 256, y * 256, 0, 0))
                to(end)
                if n > 1 and not at(i) and not byte("ffe_in") & 3:
                    return i
            raise AssertionError("the flipper did not come to its rest")
        places = [("%d clocks into the frame" % k if k else "at the frame's top", top, k, False) for k in INTO] + [
            ("in the engine's frame", g.eat("..@ffe_t_mid"), 0, True), ("behind the engine's frame", heard, 0, True),
            ("behind the sound", g.at("..@ff_t_snd1"), 0, True)]
        for key, side, bit in (("ShiftLeft", "ShiftLeft", A["FFI_LEFT"]), ("ShiftRight", "ShiftRight", A["FFI_RIGHT"]),
                               ("KeyZ", "ShiftLeft", A["FFI_LEFT"]), ("KeyM", "ShiftRight", A["FFI_RIGHT"])):
            bad = []
            for what, where, into, nxt in places:
                i = ready(side)
                to(where)
                m.bp_exec()
                c0 = m.status()["cycles"]          # (by instructions: the clocks are counted, not run for)
                while m.status()["cycles"] - c0 < into:
                    m.step()
                m.key(key, down=True, up=False)
                if nxt:                            # (the frame that begins after it)
                    to(top)
                t0 = word("ffs_t")
                to(heard)
                tried += 1
                took = word("ffs_t") != t0
                stepped += took
                if not byte("ffe_in") & bit:
                    bad.append("%s: the engine was not handed it in %s" % (what, "the next frame" if nxt else "that frame"))
                elif took and not at(i):
                    bad.append("%s: the frame had the key and took a step, and the flipper is at its rest" % what)
                m.bp_exec()
                m.key(key, down=False, up=True)
            late += ["%s, %s" % (key, b) for b in bad]
            print("     %-10s at the top and %s clocks in: that frame; in the engine's frame, behind it, behind the sound: the next   %s"
                  % (key, ", ".join(str(k) for k in INTO[1:]), "yes" if not bad else "NO"))
        m.bp_exec()
        m.run()
    for b in late:
        print("     WRONG  %s" % b)
    if stepped * 2 < tried:
        late.append("few steps")
        print("     WRONG  only %d of %d frames took a step: the flipper's move was not judged" % (stepped, tried))
    print("==== %s, %s: %d keys down at %d places of a frame, %s" % (
        card, NAMES[table], tried, len(places), "each the frame's it came in" if not late else "%d A FRAME LATE or wrong" % len(late)))
    return not late


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cards", nargs="*", default=["vga", "cga", "herc"])
    ap.add_argument("--table", choices=("eh", "k640"), nargs="*", default=["eh", "k640"])
    a = ap.parse_args()
    sys.exit(0 if all([run(c, t) for c in a.cards for t in a.table]) else 1)
