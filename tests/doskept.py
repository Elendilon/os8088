#!/usr/bin/env python3
"""DOS IS HANDED WHAT SETUP PROMISED, with kept modules on the heap (SPEC.md
66.10.7, 96.36.3.2).

    make && python3 tests/doskept.py [--machine os8088_xt_vga]
    OS88_EMU=86box python3 tests/doskept.py --machine at286_vga_sb \
        --sys build/os8088.img

The field report: a 286 with 583K of heap, Setup saying 545K and the program
handed 470K. The Control Panel had been open once, so its two images were KEPT
(SPEC.md 2.8.3) at the top of the heap with DOS's region under them - and a
kept image is a cache the plan counts as free and the posted compaction PACKED,
above a region that can never move again once DOS is running. MEMFREE.COM is
the program, `[dos_akb]` the arena it was handed, `[dos_marn]` the page's
figure. One boot, and in each state the page's figure and the next launch's
arena must be the SAME number:

  1  the Control Panel opened and closed, then the first launch. Its arena is
     the page's figure too (the dial is on Auto throughout)
  2  the page's figure on Auto, and a launch. HIBER.DRV is kept by then: every
     launch loads it, to put the sound driver away
  3  the same with the disk cache dial on 9K
  4  the read-ahead SHED when Setup opens (its record freed and its word
     zeroed, which is what mem_shed_one does)
  5  the Task Manager opened while Setup is up (the field report's own state)

...and while the program runs, no cache stands above DOS's region.

SEEN RED on the tree before the fix (9b64652a5), nine checks of ten, on MartyPC
and on 86Box's mr286 alike. The mr286: 1 handed 454K where the page says 503K;
2 promised 503K and handed 495K; 3 526K and 517K; 4 557K and 517K; 5 512K and
503K. State 5 alone went red, in some runs and not others, with the kernel
half in and dos_run's second post (SPEC.md 96.35.6) not: 469K of 477K.
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, os.path.join(ROOT, "tools"))  # FIRST: tools/heapmap.py, not
                                                 # the row of the same name
import dosmap                                                  # noqa: E402
import heapmap                                                 # noqa: E402
import os88geom                                                # noqa: E402
import os88marty as M                                          # noqa: E402
import os88mouse                                               # noqa: E402
import os88ui                                                  # noqa: E402

SYS = os.path.join(ROOT, "build", "os8088-360.img")
MEM_P_DIRW = 0xFE02
MOD_LO, MOD_HI = 0xFC40, 0xFC60         # MEM_P_MOD's range of tags
DIAL_9K = 3                             # dos_ca_runs' row
bad = []


def check(ok, what):
    print("   %s  %s" % ("ok  " if ok else "FAIL", what), flush=True)
    if not ok:
        bad.append(what)


def fixture(tmp):
    com, img = os.path.join(tmp, "MEMFREE.COM"), os.path.join(tmp, "b.img")
    subprocess.check_call(["nasm", "-f", "bin", "-o", com, os.path.join(
        ROOT, "tests", "dostrap", "memfree.asm")])
    subprocess.check_call([sys.executable, os.path.join(
        ROOT, "tools", "os88disk.py"), "-o", img, "--size", "360", com],
        stdout=subprocess.DEVNULL)
    return img


class Dos(object):
    def __init__(self, ui):
        self.ui, self.m = ui, ui.m
        self.mo = os88mouse.Mouse(marty=self.m)
        self.dm = dosmap.package()
        self.sym = {n: self.m.sym(n) for n in
                    ("mem_base", "mem_top", "spl_live", "mem_tab")}

    def cell(self, name, n=2):
        base = dosmap.instance(self.m) << 4     # read NOW: the region moves
        return int.from_bytes(self.m.read(base + self.dm[name], n), "little")

    def click(self, rect):
        self.mo.click(*dosmap.centre(self.m, dosmap.instance(self.m),
                                     self.dm, rect))

    def heap(self):
        return heapmap.Map(self.m, self.sym)

    def front(self):
        w = [x for x in self.ui.windows() if x.title.startswith("DOS")]
        self.ui.raise_window(w[0])
        M.ui_done(self.m)

    def ran(self, tag):
        """The program is up: its arena, and the heap above DOS's region"""
        M.until(self.m, lambda _=None: any(
            "READY" in r for r in (self.m.screen() or [])),
            "MEMFREE's READY", guest=240)
        kb = self.cell("dos_akb")
        seg = dosmap.instance(self.m)
        over = [c for c in self.heap().claims if c.purgeable and c.seg > seg]
        check(not over, "%s: no cache stands above DOS's region while the "
              "program runs %s" % (tag, over or ""))
        self.m.type_text(" ")
        M.until(self.m, lambda _=None: not self.cell("dos_inbr", 1),
                "the program to end", guest=120)
        M.ui_done(self.m)
        return kb

    def promise(self):
        self.front()
        if self.cell("dos_page", 1) != self.dm["DOS_PAGE_SET"]:
            self.click("dos_erect")
            M.ui_done(self.m)
        return self.figure()

    def figure(self):
        base = dosmap.instance(self.m) << 4
        raw = self.m.read(base + self.dm["dos_marn"], 8).split(b"\0")[0]
        return int(raw.decode("latin-1").strip().rstrip("+KB"))

    def back(self):
        self.click("dos_trect")
        M.ui_done(self.m)

    def launch(self, tag):
        self.back()
        self.click("dos_rrect")
        return self.ran(tag)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--machine", default="os8088_xt_vga")
    ap.add_argument("--sys", default=SYS, help="the system disk (the 1.44MB "
                    "one puts half the kernel in a 286's HMA)")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, "build")) as tmp, \
            os88ui.boot(a.sys, apps=fixture(tmp), machine=a.machine,
                        quick=True) as ui:
        m, d = ui.m, Dos(ui)
        ui.menu_pick("Apple", "Control Panel")
        M.ui_done(m)
        ui.close(ui.window("Control Panel"))
        M.ui_done(m)
        kept = [c for c in d.heap().claims if MOD_LO <= c.own < MOD_HI]
        if not any(c.hi for c in kept):
            sys.exit("doskept: FAIL: the Control Panel left no kept image on "
                     "the heap, so nothing here is about one (SPEC.md 2.8.3)")
        print("doskept: kept: %s" % ", ".join("%.1fK" % c.kb for c in kept))

        ui.path("B:/MEMFREE.COM")
        first = d.ran("1")

        say = d.promise()
        check(first == say, "1: the first launch was handed %dK and the page "
              "says %dK" % (first, say))
        got = d.launch("2")
        check(got == say, "2: Auto: promised %dK, handed %dK" % (say, got))

        base = dosmap.instance(m) << 4
        m.write(base + d.dm["dos_cache"], bytes([DIAL_9K]))
        say = d.promise()
        got = d.launch("3")
        check(got == say, "3: the dial on 9K: promised %dK, handed %dK"
              % (say, got))

        at = m.sym("mem_tab")
        for i in range(heapmap.MEM_MAX):
            rec = at + i * os88geom.MC_SIZE
            seg, _, own = struct.unpack("<HHH", m.read(rec, 6))
            if seg and own == MEM_P_DIRW:
                m.write(rec, b"\0\0")
                m.write(m.sym("dsk_rah_seg"), b"\0\0")
                break
        else:
            sys.exit("doskept: FAIL: no read-ahead is held to shed")
        say = d.promise()
        got = d.launch("4")
        check(got == say, "4: Setup opened with the read-ahead shed: promised "
              "%dK, handed %dK" % (say, got))

        d.promise()
        ui.menu_pick("Apple", "Task Manager")
        M.ui_done(m)
        d.front()
        d.click("dos_mhdd")             # a box off and on redraws the figure
        M.ui_done(m)                    # alone: the page is not read again
        d.click("dos_mhdd")
        M.ui_done(m)
        say = d.figure()
        got = d.launch("5")
        check(got == say, "5: the Task Manager opened over Setup: promised "
              "%dK, handed %dK" % (say, got))
    if bad:
        sys.exit("doskept: %d FAILED" % len(bad))
    print("doskept: ok")


if __name__ == "__main__":
    main()
