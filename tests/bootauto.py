#!/usr/bin/env python3
"""The recorder's automatic session, through a crash and a hang (SPEC.md 127.6.1).

    python3 tests/bootauto.py [--leg crash|resume]

86Box's IBM XT with a 286 and a 720KB drive, as tests/xt286boot.py has it, and
build/os8088-720.img wrapped with --auto (every test 1/64th of its length).

crash   os8088 is made to run into an invalid opcode at ui_task.events. From a
        fresh disk: every bare test passes, `h` faults, its report and its dump
        are on the floppy, the PC comes back by itself and `i` starts.
resume  the disk of a PC that was switched off in test `m`: that one is called
        hung, `n` runs to its time, and the disk says it is finished.

What is asserted is read off the FLOPPY, by the decoder a real run is read with.
"""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "unit"))
import os88box                                              # noqa: E402
import os88bootrec as B                                     # noqa: E402
import os88build                                            # noqa: E402
from harness import check, done                             # noqa: E402
from os88fat import Fat12                                   # noqa: E402


def lines(img):
    log = Fat12(img).read("AUTOLOG.TXT")
    return [log[B.AL_HDR + i * B.AL_LN:][:B.AL_LN].decode("latin1")
            for i in range(len(B.TESTS))], log


def machine(img, name):
    return os88box.launch(
        "xt640", name="bootauto-%s-%d" % (name, os.getpid()), a=img,
        kmap=os88build.at("build/kernel.map"), hold=True, fresh=True,
        temp=True,
        sets=("Machine.machine=ibmxt", "Machine.cpu_family=286",
              "Machine.cpu_speed=8000000", "Machine.mem_size=256",
              "Video.gfxcard=cga",
              "Floppy and CD-ROM drives.fdd_01_type=35_2dd",
              "Floppy and CD-ROM drives.fdd_02_type=none"))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--leg", choices=("crash", "resume"))
    a = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="bootauto") as d:
        for leg in (a.leg,) if a.leg else ("crash", "resume"):
            img = os.path.join(d, leg + ".img")
            subprocess.run(
                [sys.executable, "tools/os88bootrec.py", "wrap",
                 os88build.at("build/os8088-720.img"), "-o", img,
                 "--build", os88build.at("build"), "--auto",
                 "--auto-shift", "6"] +
                (["--hang", "ud:ui_task.events"] if leg == "crash" else []),
                check=True, cwd=ROOT)
            if leg == "resume":
                f = Fat12(img)
                e = f.find("AUTOLOG.TXT")[2]
                o = f.cluster_off(struct.unpack_from("<H", e, 26)[0])
                for i, c in enumerate("PPPPPPPPPPPP>."):
                    f.img[o + B.AL_HDR + i * B.AL_LN + 2] = ord(c)
                with open(img, "wb") as h:
                    h.write(f.img)
            with machine(img, leg) as b:
                b.wait_text("RESUME", 40000)
                b.tap("f1")
                if leg == "crash":
                    b.wait_text("Press A and leave", 90000)
                    b.cmd("step 300")
                    b.tap("a")
                    b.wait_text("AUTOMATIC TEST h", 90000)
                    b.wait_text("CPU FAULT, vector 06", 90000)
                    b.wait_text("AUTOMATIC TEST i", 180000)
                else:
                    b.wait_text("LAST TEST", 120000)
                    b.wait_text("TESTS FINISHED", 240000)
                out = os.path.join(d, leg + ".out")
                src = os.path.join(os88box.RUNS, b.name, "fdd1.img")
                with open(src, "rb") as s, open(out, "wb") as h:
                    h.write(s.read())
            ls, log = lines(out)
            print("\n".join(x.rstrip() for x in ls))
            st = "".join(x[2] for x in ls)
            if leg == "crash":
                check(st == "PPPPPPPX>.....", "the bare tests pass, h crashed "
                      "and i is under way", got=st)
                check(ls[7][17:19] == "86" and ls[7][24] == "1",
                      "h says fault 06, report 1", got=ls[7])
                rep = log[512:512 + 8000].decode("latin1")
                check("CPU FAULT, vector 06" in rep, "the report is on the "
                      "floppy")
                with open(os.path.join(d, leg + ".json")) as f:
                    js = json.load(f)
                o = next(o for _, o, n in js["syms"] if n == "ui_task.events")
                dmp = Fat12(out).read("DUMP1.BIN")
                check(log[B.AL_DMP] == 0x31 and
                      dmp[0x600 + o:0x602 + o] == b"\x0F\xFF",
                      "the dump holds the kernel, with the opcode that did it")
            else:
                check(st == "P" * 12 + "HP", "m is called hung and n ran",
                      got=st)
    done("bootauto")


if __name__ == "__main__":
    main()
