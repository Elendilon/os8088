#!/usr/bin/env python3
"""A 286 on a CPU card in an IBM XT boots (SPEC.md 41.12.1, FIELD-NOTES 78).

    make && python3 tests/xt286boot.py

The IBM XT's ROM refuses int 15h AH=88h with STC / MOV AH,86h / RETF 2, which
returns with IF = 0. xm_sniff asks it on a 286 and up, and the boot ran on
without a timer until 18.97's probe of a drive B: that is claimed and absent
waited on [ticks] for ever, at 'Looking for Drives'.

86Box's IBM XT with a 286 (tools/86box/patches/10-xt-286.patch), one drive
fitted. 86Box sets the switches from the drives it has, so the second drive is
CLAIMED here: the equipment word at 0040:0010 is written once POST has read the
boot sector, which is after POST wrote it. The negative control is
--system/--map from a build without the sti.

Then THE CARD THAT CANNOT BE WOKEN FROM A HLT BY A KEY (SPEC.md 8.1.2.1.1,
FIELD-NOTES 79): $OS88_HLTBUG=1 makes 86Box bring every such key in through
vector FFh, arrow keys are pressed at the desktop, and it must live.
"""
import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "unit"))
import os88box                                              # noqa: E402
import os88build                                            # noqa: E402
from harness import check, done                             # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--system", default=os88build.at("build/os8088-360.img"))
    ap.add_argument("--map", default=os88build.at("build/kernel.map"))
    ap.add_argument("--evidence", default=os88build.at("build/xt286boot.png"))
    a = ap.parse_args()
    os.environ["OS88_HLTBUG"] = "1"
    with os88box.launch(
            "xt640", name="xt286boot-%d" % os.getpid(), a=a.system,
            kmap=a.map, hold=True, fresh=True, temp=True,
            sets=("Machine.machine=ibmxt", "Machine.cpu_family=286",
                  "Machine.cpu_speed=8000000", "Machine.mem_size=256",
                  "Video.gfxcard=cga",
                  "Floppy and CD-ROM drives.fdd_01_type=525_2dd",
                  "Floppy and CD-ROM drives.fdd_02_type=none")) as b:
        # POST stops for F1 on the expansion unit it thinks it has (1801)
        b.wait_text("RESUME", 40000)
        b.tap("f1")
        b.until(lambda: b.memr(0x7DFE, 2) == b"\x55\xAA", "the boot sector",
                guest_ms=30000, step_ms=5)
        eq = b.memr(0x410, 1)[0]
        check(eq & 0xC1 == 0x01, "one drive fitted", got=hex(eq))
        b.cmd("memw 0x410 %02X" % (eq | 0x40))
        try:
            b.kernel_up(guest_ms=45000)
        except SystemExit as e:
            b.shot(a.evidence)
            check(False, "the 286 XT reaches a live desktop",
                  "xm_sniff must give IF back after int 15h: with it clear, "
                  "the drive B: probe's fdd_wait never ends.",
                  got={"error": str(e), "ticks": b.word("ticks"),
                       "regs": b.cmd("regs")})
        else:
            v = b.memr(0xFF859, 6)
            check(v == bytes.fromhex("f9b486ca0200"),
                  "the ROM refuses int 15h with STC / MOV AH,86h / RETF 2")
            check(b.byte("cpu_tier") == 1, "the CPU is a 286 to the kernel")
            check(b.byte("fdd_dbg_eqp") == 2 and b.byte("fdd_dbg_ran") & 2,
                  "two drives claimed, and unit 1 was probed")
            t0 = b.word("ticks")
            b.until(lambda: b.word("ticks") != t0, "IRQ0 after the desktop",
                    guest_ms=1000, step_ms=20)
            check(True, "timer ticks advance after the desktop")
            check(b.memr(b.sym("sch_idle_body.rearm") - 1, 1) == b"\x90",
                  "a CPU card in an XT is not halted")
            x0 = b.pointer()
            for c in (0x4B, 0x48) * 6:
                b.cmd("key down 0x%X" % c)
                b.cmd("step 150")
                b.cmd("key up 0x%X" % c)
                b.cmd("step 150")
            t0 = b.word("ticks")
            b.cmd("step 1000")
            n = (b.word("ticks") - t0) & 0xFFFF
            check(15 <= n <= 21, "twelve keys later the desktop is alive",
                  "a key that ends a hlt comes in through vector FFh here",
                  got={"ticks in 1 s": n, "regs": b.cmd("regs")})
            check(b.pointer() != x0, "...and the keys moved the pointer")
            b.shot(a.evidence)
    done("xt286boot")


if __name__ == "__main__":
    main()
