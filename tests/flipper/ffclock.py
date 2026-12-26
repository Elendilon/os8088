#!/usr/bin/env python3
"""Floppy Flipper: A TABLE THAT HAS BEEN OPEN FOR EIGHT MINUTES GOES ON (FLIPPER-SPEC 118.16).

    python3 tests/flipper/ffclock.py [vga|cga|herc ...] [--table esc|k640|eh ...] [--only attract|game|cradle|wake|flash]
                                     [--before TICKS] [--frames N]

The VGA's colours run on a clock of REFRESHES, [ffv_now], a word that wraps: 32,768 of them are 7 minutes
48 seconds from the table's launch, 65,536 are 15 minutes 36. A time is compared with it as a DIFFERENCE,
and a difference's sign is not what JG reads after a SUB: at the clock's half the two numbers are one
either side of 8000h, the subtraction overflows, and "is this run's time still to come" answered yes for
the record that ends the list of the runs awake (118.3), whose time has always come. The walk went on
through the module's own bytes and stepped whatever it took for a run: on ESCAPEMENT it took the clock
itself for one, whose ticks are 0, and never came back - the owner's freeze, 2026-12-26, with a ball held
on a flipper and no key answered.

So: the shipped engine, and the game made as old as that by moving the clock and every time kept against
it alike (the next step of every run and cycle, the ball's): a game `--before` ticks short of the half and
of the wrap, played on past it, in attract, with a ball waiting on the plunger, and with a ball held on a
raised flipper. Held to:

  every frame ends            (a frame that has not ended in five seconds of the guest has not)
  a step is a run's           at ffv_pruns' step the record is one of the table's runs, and one that is
                              awake (a breakpoint, while the clock is by the half or the wrap)
  no run is left behind       past it, each run that is awake has its next step within its ticks of now,
                              and each cycle of a table with cycles within its period (the compare as it
                              was before the list left one that fell due across the half standing for
                              fifteen minutes)

The clock is put an even and an odd number of ticks short (a frame is two): a run's next step falls on
either side of the half, and one that fell due across it was the one left standing.

And what else was found wrong on a word that wraps (118.16), each red with its mend out:

  ESCAPEMENT, the VGA   THE TABLE STOPPED AND WENT ON (a freeze, as midnight's): with no run awake the walk
                        puts "none is due before" 32,767 ticks on, and the runs that woke were not looked
                        at until a look changed or the view crossed the table's middle. And the same with
                        49,152 ticks gone by while they slept (the barrel, shut for eleven minutes): the
                        old next step reads as far ahead. Held to: every run awake steps within its ticks.
  Event Horizon         A LAMP'S FLASH ACROSS THE HALF OF THE MODEL'S CLOCK ([ffs_t], steps: 3 min 54 s
                        of a game at 140 a second): one that ends behind the half is lit until then and
                        no longer (it went out at once); one that ends in the frame before it goes out
                        (it stayed lit for 7.8 minutes).

A card with no palette (the CGA, the Hercules) has no such clock: the frames alone, with the engine's own
count of ticks (a word of 65,536 PIT counts, an hour) put by its wrap, and Event Horizon's flash.
Exit status 1 when a frame does not end, a step is nobody's, a run stands or a flash is wrong.
"""
import argparse
import math
import os
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
import os88ui              # noqa: E402

NAMES = {"eh": "Event Horizon", "k640": "640K", "esc": "ESCAPEMENT"}
HORIZONS = (0x8000, 0x0000)           # the clock's half (where JG is wrong) and its wrap
AFTER = 160                           # ticks past it: the list's end is 100 behind, "far behind" is 64
STUCK = 5                             # guest seconds: a frame is 29 ms, a late one 43


def equ(name, *files):
    for f in files:
        m = re.search(r"^%s\s+equ\s+(\w+)" % name, (ROOT / "apps/flipper" / f).read_text(), re.M)
        if m:
            return int(m.group(1), 0)
    raise KeyError(name)


def s16(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


class Stuck(Exception):
    pass


def run(card, table, only, before, frames):
    import fffeel
    import ffe1
    import ffe10
    B = Path(os.environ.get("FF_BUILD") or ROOT / "build")
    img, fl, ball_r, A = fffeel.table_of(table, B)
    machine = fffeel.BIG.get(table, ffe1.MACHINE)[card]
    RN, PG = equ("RN_SIZE", "ffvpal.inc"), equ("PG_SIZE", "ffvpal.inc")
    RN_TICKS = equ("RN_TICKS", "ffvpal.inc")
    MAXCYC = equ("FFV_MAXCYC", "ffvga.asm")
    bad, notes = [], []
    with os88ui.boot("build/os8088-%d.img" % (720 if "herc_720" in machine else 360), apps=str(img), machine=machine, quick=True) as ui:
        g = ffe10.launch(ui, card)
        m = g.m
        end = g.eat("..@ffe_t_out")
        vga = card == "vga"
        ew = lambda n, k="H": struct.unpack("<" + k, m.read(g.eat(n), struct.calcsize("<" + k)))      # noqa: E731
        vw = lambda n: g.word(g.vat(n))                                                               # noqa: E731

        def frame(stop=None):
            """To the frame's end; `stop(registers)` at each stop on the way that is not the end."""
            while True:
                m.run()
                if m.wait_stop(STUCK) != "breakpoint":
                    raise Stuck()
                r = m.regs()
                if m.lin(r["cs"], r["ip"]) == end:
                    return
                stop(r)

        def runs():
            """-> [(its record, awake)] of a palette by state's runs; [] for a table with cycles."""
            if not vga or not vw("ffv_pbk"):
                return []
            r0, n = vw("ffv_prr"), (vw("ffv_prge") - vw("ffv_prg")) // PG
            wake = g.word(g.vat("ffv_pwant") + A["FFPL_WAKE"])
            return [(r0 + i * RN, bool(wake >> i & 1)) for i in range(n)]

        def clock(to):
            """THE GAME IS AS OLD AS `to`: the clock, and every time kept against it, moved alike."""
            if not vga:                                   # (the engine's ticks of 65,536 PIT counts: every use is a difference)
                d = to - ew("ffe_subs")[0] & 0xFFFF
                for n in ("ffe_subs", "ffe_psubs", "ffe_vsubs", "ffe_fsubs", "ffe_tsubs"):
                    m.write(g.eat(n), struct.pack("<H", ew(n)[0] + d & 0xFFFF))
                return
            d = to - vw("ffv_now") & 0xFFFF
            at = [g.vat(n) for n in ("ffv_now", "ffv_prx", "ffv_pbn")]
            if vw("ffv_pbk"):
                at += [g.vbase + r for r, _ in runs()]
            else:
                at += [g.vat("ffv_cnext") + 2 * i for i in range(min(vw("ffv_ncyc"), MAXCYC))]
            for a in at:
                m.write(a, struct.pack("<H", g.word(a) + d & 0xFFFF))

        def now():
            return vw("ffv_now") if vga else ew("ffe_subs")[0]

        def behind(what):
            """After the horizon: no run that is awake, no cycle, is left with its time out of reach."""
            if not vga:
                return
            t = now()
            if vw("ffv_pbk"):
                for i, (r, awake) in enumerate(runs()):
                    nxt, ticks = g.word(g.vbase + r), g.word(g.vbase + r + RN_TICKS)
                    if awake and not -64 < s16(nxt - t) <= ticks:
                        bad.append("%s: run %d is awake and its next step is %d ticks from now (it steps every %d)" % (what, i, s16(nxt - t), ticks))
            else:
                for i in range(min(vw("ffv_ncyc"), MAXCYC)):
                    nxt, per = g.word(g.vat("ffv_cnext") + 2 * i), g.word(g.vat("ffv_cper") + 2 * i)
                    if not -8 < s16(nxt - t) <= per:
                        bad.append("%s: cycle %d has its next step %d ticks from now (its period is %d)" % (what, i, s16(nxt - t), per))

        def across(what):
            """Past the clock's half and past its wrap, `frames` frames at most each. -> False: the game is gone."""
            for h, short in [(h, b) for h in HORIZONS for b in ((before, before + 1) if vga else (before,))]:
                name = "%s, the clock at %04Xh less %d" % (what, h, short)
                clock(h - short & 0xFFFF)
                step = vga and vw("ffv_pbk") and "..@ffv_q_rstep" in g.v and g.vat("..@ffv_q_rstep")
                m.bp_exec(*([end, step] if step else [end]))
                n, steps = 0, [0]

                def stepped(r):                           # (the runs awake as they are AT the step: a look may wake one in this image)
                    steps[0] += 1
                    recs = dict(runs())
                    if not recs.get(r["bx"]):
                        bad.append("%s: frame %d, the clock %04Xh: a step was taken for the record at %04Xh, which is %s"
                                   % (name, n, now(), r["bx"], "a run asleep" if r["bx"] in recs else "no run"))
                try:
                    while n < frames and s16(now() - h) < AFTER:
                        frame(stepped)
                        n += 1
                except Stuck:
                    m.pause()
                    r = m.regs()
                    bad.append("%s: FRAME %d NEVER ENDED, the clock %04Xh; the guest is at %04X:%04X in the %s"
                               % (name, n, now(), r["cs"], r["ip"], "video module" if m.lin(r["cs"], 0) == g.vbase else
                                  "engine" if m.lin(r["cs"], 0) == g.ebase else "kernel or the spine"))
                    return False
                m.bp_exec(end)
                if s16(now() - h) < AFTER:
                    bad.append("%s: %d frames and the clock is at %04Xh" % (name, n, now()))
                behind(name)
                notes.append("%s %04Xh less %d: %d frames%s" % (what, h, short, n, ", %d steps" % steps[0] if step else ""))
            return True

        def woken():
            """ESCAPEMENT, the VGA: the table stopped (every run asleep), and went on - at once, and with 49,152 ticks gone by
            in its sleep. Each run awake steps within its ticks of now."""
            FREEZE = equ("FFST_FREEZE", "ffesca.inc")
            for gone in (0, 0xC000):
                name = "the table stopped and went on" + (", %d ticks gone by in its sleep" % gone if gone else "")
                st = ew("ffs_state")[0]
                for a, b in (("ffs_fz_st", "ffs_state"), ("ffs_fz_t", "ffs_timer"), ("ffs_fz_clip", "ffs_clip")):
                    m.write(g.eat(a), struct.pack("<H", ew(b)[0]))
                m.write(g.eat("ffs_timer"), struct.pack("<H", 80))
                m.write(g.eat("ffs_state"), struct.pack("<H", FREEZE))
                for _ in range(10):
                    frame()
                if any(awake for _, awake in runs()):
                    bad.append("%s: runs are awake with the table stopped" % name)
                for n in ("ffv_now", "ffv_prx", "ffv_pbn"):       # (the clock went on; the runs slept)
                    m.write(g.vat(n), struct.pack("<H", vw(n) + gone & 0xFFFF))
                for _ in range(40):
                    frame()
                    if ew("ffs_state")[0] == st:
                        break
                else:
                    bad.append("%s: the table did not go on" % name)
                for _ in range(45):                       # (a run that stands is 64 ticks behind by then, whatever it was)
                    frame()
                if not any(awake for _, awake in runs()):
                    bad.append("%s: no run woke" % name)
                behind(name)
                notes.append("%s: %d runs awake" % (name, sum(awake for _, awake in runs())))

        def flash():
            """Event Horizon: a lamp's flash whose end is behind the half of the model's clock, and one whose end is in the
            frame before it. Lit until its end, and out within two frames of it."""
            lamp = 43                                     # (the jackpot's: lit for a while after one, by nothing else)
            for t0, till in ((0x7FE0, 0x8010), (0x7FE1, 0x7FFE)):
                name = "a flash until step %04Xh" % till
                m.write(g.eat("ffs_t"), struct.pack("<H", t0))
                m.write(g.eat("ffe_fl") + 2 * lamp, struct.pack("<H", till))
                m.write(g.eat("ffe_flmin"), struct.pack("<H", till))
                m.write(g.eat("ffe_flon") + lamp, b"\1")
                m.write(g.eat("ffe_flact"), b"\1")
                m.write(g.eat("ffe_pdirty"), b"\1")
                out = None
                for n in range(40):
                    frame()
                    t, on = ew("ffs_t")[0], m.read(g.eat("ffe_flon") + lamp, 1)[0]
                    left = s16(till - t)
                    if on and left <= -16 and out is None:
                        bad.append("%s: lit %d steps after its end (step %04Xh)" % (name, -left, t))
                        out = t
                    if not on and out is None:
                        out = t
                        if left > 0:
                            bad.append("%s: out %d steps before its end (step %04Xh)" % (name, left, t))
                if out is None:
                    bad.append("%s: still lit at step %04Xh" % (name, ew("ffs_t")[0]))
                notes.append("%s: out at step %04Xh" % (name, out or 0))

        m.bp_exec(end)
        for _ in range(8):
            frame()
        alive = True
        if only in (None, "attract"):
            for _ in range(40):
                frame()
            alive = across("attract")
        if alive and only != "attract":
            m.key("Enter")
            for _ in range(120):
                frame()
            if ew("ffe_attr", "B")[0]:
                bad.append("no game began")
            if only in (None, "game"):
                alive = across("a ball waiting")
            if alive and only in (None, "wake") and table == "esc" and vga:
                woken()
            if alive and only in (None, "flash") and table == "eh":
                flash()
        if alive and only in (None, "cradle"):
            # the right flipper's key down, the flipper up, the ball put over it and left to lie (fffeel.py's cradle)
            i = next(j for j, f in enumerate(fl) if f["key"] == "R")
            f = fl[i]
            m.write(g.eat("ffs_state"), b"\0\0")
            m.write(g.eat("ffs_level"), b"\0\0")
            m.key("ShiftRight", down=True, up=False)
            for _ in range(40):
                frame()
                if ew("ffs_fp", "4H")[i] == f["swing"]:
                    break
            ang = (f["rest"] + f["dir"] * f["swing"]) * 2 * math.pi / 1024
            x = f["px"] / 256 + math.cos(ang) * .5 * f["len"] / 256
            y = f["py"] / 256 + math.sin(ang) * .5 * f["len"] / 256 - 22
            m.write(g.eat("ffs_x"), struct.pack("<iihh", round(x) * 256, round(y) * 256, 0, 0))
            m.write(g.eat("ffs_fside"), bytes(8))
            for k in ("ffp_fsz", "ffk_band"):
                if k in g.e:
                    m.write(g.eat(k), b"\0")
            for _ in range(60):
                frame()
            alive = across("a ball held on the %s flipper" % f["name"])
            if alive:
                bx, by = (v / 256 for v in ew("ffs_x", "ii"))
                if ew("ffs_state")[0] or abs(bx - f["px"] / 256) > f["len"] / 256 + 12 or abs(by - f["py"] / 256) > f["len"] / 256 + 12:
                    bad.append("the ball was not held: it is at (%d, %d), state %d" % (bx, by, ew("ffs_state")[0]))
                m.key("ShiftRight", down=False, up=True)
        if alive:
            m.bp_exec()
            m.run()
    for n in notes:
        print("     %s" % n)
    for b in bad:
        print("     WRONG  %s" % b)
    print("==== %s, %s: %s" % (card, NAMES[table], "the game goes on past the clock's half and its wrap" if not bad else "%d WRONG" % len(bad)))
    return not bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cards", nargs="*", default=["vga"])
    ap.add_argument("--table", choices=("esc", "k640", "eh"), nargs="*", default=["esc", "k640", "eh"])
    ap.add_argument("--only", choices=("attract", "game", "cradle", "wake", "flash"))
    ap.add_argument("--before", type=int, default=40, help="ticks short of the horizon the clock is put at")
    ap.add_argument("--frames", type=int, default=400)
    a = ap.parse_args()
    sys.exit(0 if all([run(c, t, a.only, a.before, a.frames) for c in a.cards for t in a.table]) else 1)
