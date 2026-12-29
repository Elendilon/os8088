#!/usr/bin/env python3
"""Floppy Flipper: WHAT FITS, PLAYS (FLIPPER-SPEC 122.4). A launch with so many KB free at the desktop and no more.

    python3 tests/flipper/ffmem.py [vga|cga|herc] [--free 454] [--tables eh,k640,esc,ways] [--refuse KB]

The rest of the heap is held by one claim that is pinned, before the window opens. Each table is then started as a player does. It must
be in play, and what its file says a launch wants (FFT_NEED) must be no less than what one took at its most, counted off the heap at
every read's end, and no more than 10KB over it. --refuse KB: with that much left the window says no, before the disk is asked for anything.
FF_NOBUILD=1: build/ is there already.
"""
import argparse
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
import heapmap as H        # noqa: E402
import os88marty as M      # noqa: E402
import os88ui              # noqa: E402
import ffe1                # noqa: E402

A = ffe1.T.A
CODE = {"eh": "ffeh", "k640": "ffk640", "esc": "ffesc", "ways": "ffoc"}
IMG = {"eh": "event360.img", "k640": "640k-360.img", "esc": "escape-t720.img", "ways": None}
RIDER = 64 * int(re.search(r"^FF_FINCR +equ +(\d+) \* 64", (ROOT / "apps/flipper/flipper.asm").read_text(), re.M).group(1))
MACHINE = {"vga": "os8088_xt_vga_720b", "cga": "os8088_5150_cga_720b_gla", "herc": "os8088_5150_herc_720_gla"}


def claims(m):
    raw = m.read(m.sym("mem_tab"), H.MEM_MAX * H.MC_SIZE)
    return [H.Claim(raw[i * H.MC_SIZE:(i + 1) * H.MC_SIZE]) for i in range(H.MEM_MAX)]


def leave(m, kb):
    """One pinned claim over all but kb KB of what is free (the kernel's caches count as free)."""
    word = lambda n: struct.unpack("<H", m.read(m.sym(n), 2))[0]                # noqa: E731
    m.pause()
    cl = claims(m)
    slot = next(i for i, c in enumerate(cl) if not c.seg)
    base, top = word("mem_base"), word("mem_top")
    free = top - base - sum(c.para for c in cl if c.seg and not c.purgeable)
    at, best = base, (0, 0)
    for s, e in sorted((c.seg, c.end) for c in cl if c.seg) + [(top, top)]:
        best = max(best, (s - at, s))
        at = max(at, e)
    take = free - kb * 64
    assert 0 < take <= best[0], "%d KB free: %d cannot be left" % (free // 64, kb)
    seg = best[1] - take & ~31
    m.write(m.sym("mem_tab") + slot * H.MC_SIZE, struct.pack("<5H", seg, best[1] - seg, 0xFF13, 0, 0))
    m.run()
    return free // 64


def run(card, table, kb, refuse):
    own = ROOT / "build" / "flipper" / ("mem-%s-%s-%d.img" % (card, table, os.getpid()))
    own.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / "build" / (IMG[table] or ffe1.WAYS[card] + "360.img"), own)
    try:
        with os88ui.boot("build/os8088-%d.img" % (720 if card == "herc" else 360), apps=str(own), machine=MACHINE[card], quick=True) as ui:
            m = ui.m
            M.guest_sleep(m, 3)
            had = leave(m, refuse or kb)
            ffe1.Game.TABLE = CODE[table]
            g = ffe1.Game(ui, card)
            M.until(m, lambda _: (g.rebase(), m.read(g.at("ff_pre"), 1)[0])[1] >= 3, "the engine and the module ready", guest=90)
            M.guest_sleep(m, 1)
            g.rebase()
            m.pause()
            m.bp_exec(g.at("ff_memory"))
            m.run()
            m.key("Enter")
            assert m.wait_stop(60) == "breakpoint", "Enter was not a launch"
            q = m.regs()
            back = m.lin(q["cs"], struct.unpack("<H", m.read(m.lin(q["ss"], q["sp"]), 2))[0])
            m.bp_exec(back)
            m.run()
            assert m.wait_stop(60) == "breakpoint"
            q = m.regs()
            wants, has = q["ax"], q["bx"]

            def mine():
                """What the game holds, but the shell and what "Reload tables" keeps: a launch may take those back, and counts them free."""
                shell = g.word(g.at("ff_wds")) if m.read(g.at("ff_shin"), 1)[0] else 0
                rider = RIDER if card == "cga" and g.word(g.at("ff_link") + A["FFL_FINC"]) else 0      # (the flippers' code, behind another claim where the memory is over)
                return sum(c.para for c in claims(m) if c.seg and g.seg in (c.own, c.seg) and c.seg != shell) - g.word(g.at("ff_kpar")) - rider
            began, most = mine(), 0
            if refuse:
                m.bp_exec(g.at("ff_load"))
                m.run()
                m.wait_stop(4)
                err = m.read(g.at("ff_err"), 1)[0]
                ok = has < wants and err == 5 and mine() == began
                print("  %-4s %-4s %d KB free of %d: wants %d, has %d; said no (%d), no claim: %s" % (card, table, refuse, had, wants, has, err, ok))
                return ok
            if has < wants:
                print("  %-4s %-4s %d KB free of %d: wants %d, has %d: refused by the window   WRONG" % (card, table, kb, had, wants, has))
                return False
            begin, no, read = g.at("..@ff_t_loaded"), g.at("ff_unload"), g.at("..@ff_t_decomp0")
            fmore = g.at("ff_ballmore")
            m.bp_exec(begin, no, read, fmore)
            while True:
                m.run()
                if m.wait_stop(200) != "breakpoint":
                    M.write_png_rgb(str(ROOT / "build/flipper/mem-stuck.png"), *m.fbuf())
                    raise SystemExit("%s %s: the launch came to nothing (wants %d, has %d, ff_err %d): build/flipper/mem-stuck.png" % (
                        card, table, wants, has, m.read(g.at("ff_err"), 1)[0]))
                q = m.regs()
                at = m.lin(q["cs"], q["ip"])
                if at != begin:                    # (what is claimed for speed when all the rest is there is no part of it)
                    most = max(most, mine())
                if at in (begin, no):
                    break
            took = (most - began + 63) // 64
            ok = at == begin
            left = sum(c.para for c in claims(m) if c.seg and not c.purgeable)
            word = lambda n: struct.unpack("<H", m.read(m.sym(n), 2))[0]        # noqa: E731
            free = (word("mem_top") - word("mem_base") - left) / 64
            more = ""
            if ok and card == "herc":
                s = g.word(g.at("ff_link") + A["FFL_BALL1"])
                more = "; %d of the ball's shifts ready" % (struct.unpack("<H", m.read(m.lin(s, 0), 2))[0] if s else 0)
            m.bp_exec()
            m.run()
            if ok:
                M.guest_sleep(m, 2)
                g.ebase = m.lin(g.word(g.at("ff_eds")), 0)
                f0 = g.word(g.eat("ffe_frames"))
                M.guest_sleep(m, 1)
                ok = g.word(g.eat("ffe_frames")) - f0 > 10
            good = ok and wants >= took and wants <= took + 10
            print("  %-4s %-4s %d KB free of %d: wants %d, took %d at its most, has %d: %s, %.1f KB free in play%s%s" % (
                card, table, kb, had, wants, took, has, "in play" if ok else "NOT IN PLAY (%d)" % m.read(g.at("ff_err"), 1)[0], free, more, "" if good else "   WRONG"))
            return good
    finally:
        own.unlink()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("card", choices=sorted(MACHINE))
    ap.add_argument("--free", type=int, default=454)
    ap.add_argument("--tables", default="eh,k640,esc,ways")
    ap.add_argument("--refuse", type=int)
    a = ap.parse_args()
    os.chdir(ROOT)
    if not os.environ.get("FF_NOBUILD"):
        subprocess.run(["make"] + ["build/" + i for t in a.tables.split(",") for i in ([IMG[t]] if IMG[t] else ["eightvga360.img", "eightcga360.img"])], check=True, stdout=subprocess.DEVNULL)
    ok = all([run(a.card, t, a.free, a.refuse) for t in a.tables.split(",")])
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
