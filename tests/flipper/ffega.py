#!/usr/bin/env python3
"""Floppy Flipper: AN EGA'S FOUR COLOURS ARE THE CGA'S (FLIPPER-SPEC 97.6, 124.1). On 86Box, an 8088 with an IBM EGA: MartyPC has none.

    python3 tests/flipper/ffega.py [ways|k640|esc|eh ...] [--break ground]
    python3 tests/flipper/ffega.py ways --first       # a CGA, on MartyPC: the first image is in the table's own pair

A game is begun and each pair a table has (3D8h, 3D9h: FFBK_PAL's) is told to the module as the table tells it. The glass must then
have the pair's four colours and no other, as a CGA has them; in a pair of 640 dots, which an EGA in four colours cannot show, black,
two greys and white. A table that has no pair: black, cyan, red and white. The view is one that has all four.
--break ground: the ground's register is not written, the sea black.
FF_NOBUILD=1: the disks are there already. Pictures: build/flipper/ega-<table>-<pair>.png
"""
import argparse
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
os.environ.setdefault("OS88_BOOTCACHE", "0")
import ffrate              # noqa: E402
import os88marty as M      # noqa: E402
import os88ui              # noqa: E402
import ffe1                # noqa: E402

A = ffe1.T.A
TABLES = {"ways": ("ffoc", "eightcga360.img", 6), "k640": ("ffk640", "640k-360.img", 11), "eh": ("ffeh", "event360.img", 0),
          "esc": ("ffesc", "escap360.img", None)}
IRGB = [(0, 0, 0), (0, 0, 170), (0, 170, 0), (0, 170, 170), (170, 0, 0), (170, 0, 170), (170, 85, 0), (170, 170, 170),
        (85, 85, 85), (85, 85, 255), (85, 255, 85), (85, 255, 255), (255, 85, 85), (255, 85, 255), (255, 255, 85), (255, 255, 255)]


def meant(mode, colour):
    """The pair's colours on a CGA, IRGB."""
    if mode & 0x10:
        return [0, 7, 8, 15]
    three = (3, 4, 7) if mode & 4 else (3, 5, 7) if colour & 0x20 else (2, 4, 6)
    return [colour & 15] + [c | (colour & 0x10) >> 1 for c in three]


def near(c):
    return min(range(16), key=lambda i: sum((a - b) ** 2 for a, b in zip(IRGB[i], c)))


def run(table, how):
    code, img, n = TABLES[table]
    card, machine = ffrate.machine("8088-4.77-ega")
    ffe1.Game.TABLE = code
    bad = 0
    with os88ui.boot("build/os8088-360.img", apps="build/" + img, machine=machine, quick=True) as ui:
        g = ffe1.Game(ui, card)
        g.start()
        m = g.m
        assert m.read(g.vat("ffv_ega"), 1)[0], "the module does not know that it is an EGA"
        if how == "ground":
            m.pause()
            a = g.vat("ffv_cregs")
            c = m.read(a, 0x60)
            m.write(a + c.index(b"\xB9\x00\x07"), b"\xB9\x01\x07")       # MOV CX, 0700h: from register 1 on
            m.run()
        rec = m.read(g.vat("ffv_fj"), 3072)
        at = struct.unpack_from("<H", rec, A["FFJ_FLS"])[0]
        at = struct.unpack_from("<H", rec, at + A["FFBK_PAL"])[0] if at else 0
        if n is None:
            n = len(json_sets())
        pairs = [tuple(rec[at + 2 * i:at + 2 * i + 2]) for i in range(n)] if at and n else [None]
        for i, p in enumerate(pairs):
            for _ in range(5):
                M.guest_sleep(m, .4)
                m.pause()
                if p:
                    m.write(g.vat("ffv_cset"), bytes(p))                   # (FFV_CSET's, which the next sync takes)
                m.run()
                M.guest_sleep(m, .12)
                m.pause()
                w, h, rgb = m.fbuf()
                mine = not p or m.read(g.vat("ffv_cset"), 2) == bytes(p)   # (attract has a mood of its own, and may have told it just now)
                m.run()
                if mine:
                    break
            M.write_png_rgb(str(ffe1.OUT / ("ega-%s-%d.png" % (table, i))), w, h, rgb)
            have = {}
            for q in range(0, len(rgb), 3):
                c = near(rgb[q:q + 3])
                have[c] = have.get(c, 0) + 1
            want = set(meant(*p) if p else [0, 11, 12, 15])
            got = {c for c, k in have.items() if k > 40}
            ok = got == want
            bad += not ok
            print("  %s, pair %d %s: %s on the glass%s" % (table, i, "%02Xh %02Xh" % p if p else "(none)", sorted(got), "" if ok else ", and not %s   WRONG" % sorted(want)))
    return bad


def first(table):
    """A launch's first image on a CGA: the ground was black in it before the table's pair was told."""
    code, img, n = TABLES[table]
    ffe1.Game.TABLE = code
    with os88ui.boot("build/os8088-360.img", apps="build/" + img, machine=ffe1.MACHINE["cga"], quick=True) as ui:
        g = ffe1.Game(ui, "cga")
        g.start()
        m = g.m
        m.pause()
        rec = m.read(g.vat("ffv_fj"), 3072)
        at = struct.unpack_from("<H", rec, struct.unpack_from("<H", rec, A["FFJ_FLS"])[0] + A["FFBK_PAL"])[0]
        m.bp_exec(g.vat("ffv_v_flip"))
        m.run()
        assert m.wait_stop(60) == "breakpoint"
        w, h, rgb = m.fbuf()
    have = {}
    for q in range(0, len(rgb), 3):
        c = near(rgb[q:q + 3])
        have[c] = have.get(c, 0) + 1
    got, want = {c for c, k in have.items() if k > 400}, set(meant(*rec[at:at + 2]))
    print("  %s, a CGA's first image: %s on the glass, its first pair's %s" % (table, sorted(got), sorted(want)))
    return got != want


def json_sets():
    sys.path.insert(0, str(ROOT / "tools"))
    import ffesc
    return ffesc.cga_sets()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("tables", nargs="*", default=["ways"])
    ap.add_argument("--break", dest="how", choices=("ground",))
    ap.add_argument("--first", action="store_true")
    a = ap.parse_args()
    os.chdir(ROOT)
    ffe1.OUT.mkdir(parents=True, exist_ok=True)
    if not os.environ.get("FF_NOBUILD"):
        subprocess.run(["make"] + ["build/" + TABLES[t][1] for t in a.tables], check=True, stdout=subprocess.DEVNULL)
    bad = sum(first(t) if a.first else run(t, a.how) for t in a.tables)
    print("RED" if bad else "green")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
