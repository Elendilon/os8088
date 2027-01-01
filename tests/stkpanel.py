#!/usr/bin/env python3
"""The stack-overflow DEATH PANEL (SPEC.md 8.8), end to end on MartyPC.

    make && python3 tests/stkpanel.py [--machine os8088_5150_cga_gla]

`sch_diepanel` is the one path in the scheduler nothing else reaches: it runs
only when a task's canary has already been overwritten, and then the machine
never runs anything again. Since kernel size pass 25 the line is ONE
sentence: the slot and the parked SP are written as hex over two runs of
placeholder zeros in `sch_s_over` (`.text`), the sentence is drawn by one
`font_run` at x = 8, and the owner's name by a second at the constant x the
sentence ends at. (Until then it was seven draws and a pen in memory, and
this row read the pen and the last digit drawn.)
This asks for it directly: boot a desktop, pause, zero TASK 0's canary word
(the UI task's, at STK0_BOT in LOW_SEG), and let the next switch away from it
find the corpse. What must hold:

  1. the CPU parks at `sch_diepanel.hang` - the panel ran to its end;
  2. the second draw - the name - was of the UI task's literal, at the x the
     34-character sentence ends at: SI and CX as `font_run` hands them back
     (it keeps every register), so instance 0xFF took the literal's arm and
     the name does not land on the sentence;
  3. the sentence in memory reads
     "STACK OVERFLOW  TASK 00  SP xxxx  " with xxxx the SP task 0's record
     holds - slot 0 as two digits, and the SP field the parked SP and not
     the slot or the instance.

Broken on purpose, BY READING ONLY (kernel size pass 25's agents ran no
rows; whoever runs this first should do it once): `mov al, [sch_cur]` and
`mov ax, [bx+sch_tasks+T_SP]` exchanged in sch_diepanel - 3 FAILS (the SP
field prints the slot word); the `cmp al, 0xFF` made `cmp al, 0xFE` - 2 FAILS
(SI is a record's name, not the literal).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "tools"))
import os88marty                                            # noqa: E402
import os88sym                                              # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SDP_X = 8
SENT = "STACK OVERFLOW  TASK 00  SP %04X  "     # 34 characters, then the name


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--machine", default="os8088_5150_cga_gla")
    ap.add_argument("--image", default="build/os8088-360.img")
    a = ap.parse_args(argv)
    os.chdir(ROOT)
    eq = os88sym.equates()
    low, bot = eq["LOW_SEG"], eq["STK0_BOT"]
    t_sp = eq["T_SP"]
    bad = []
    with os88marty.launch(a.image, machine=a.machine,
            boot=False) as m:
        m.run()
        os88marty.kernel_up(m)      # the boot gate on STATE (SOAK-SPEED 4)
        os88marty.no_saver(m)
        m.pause()
        canary = (low << 4) + bot
        was = m.read(canary, 2)
        m.write(canary, b"\x00\x00")
        hang = m.sym("sch_diepanel.hang")
        m.bp_exec(hang)
        m.run()
        st = m.wait_stop(120)
        m.breakpoints([])
        r = m.regs()
        ip = (r["cs"] << 4) + r["ip"]
        sp0 = int.from_bytes(m.read(m.sym("sch_tasks") + t_sp, 2), "little")
        want = SENT % sp0
        got = m.read(m.sym("sch_s_over"), len(want) + 1)
        s_ui = m.sym("sch_s_ui") - (os88sym.KERNEL_SEG << 4)
    print("   canary was %s; the CPU stopped at %05X (.hang is %05X)"
          % (was.hex(), ip, hang))
    if st is None or ip != hang:
        bad.append("1: the panel never reached .hang")
    x = SDP_X + 8 * len(want)
    print("   the name's draw: SI %04X (sch_s_ui is %04X), x = %d (want %d)"
          % (r["si"], s_ui, r["cx"], x))
    if r["si"] != s_ui or r["cx"] != x:
        bad.append("2: the name was drawn from %04X at x = %d, want the UI "
                   "task's literal %04X at %d" % (r["si"], r["cx"], s_ui, x))
    print("   the sentence %r; task 0's parked SP %04X" % (got, sp0))
    if got != want.encode("ascii") + b"\0":
        bad.append("3: the sentence reads %r, want %r" % (got, want))
    if bad:
        print("stkpanel: FAIL")
        for b in bad:
            print("   " + b)
        return 1
    print("stkpanel: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
