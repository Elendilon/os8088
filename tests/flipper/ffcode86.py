#!/usr/bin/env python3
"""apps/flipper/ffcode.inc and ffdiff.asm under Unicorn's 8086, against tools/ffcode.py (docs/FLIPPER-SPEC.md 126.16).

    python3 tests/flipper/ffcode86.py [--break copy|start]

Every stream of the package's parts, made of build/'s modules, unpacked at the end of its own output, as op_fetch has
it, and from another segment, as what "Reload tables" keeps is: the module, byte for byte, and nothing written past it.
Then the code streams damaged as ffunz86.py damages its own: no byte written outside the output's place, none read
but there, in the stream and the code's, and an end. (The Hercules's second half is code that runs, as a module is:
damaged, it may do anything, and a sum is what there is against that.)

--break takes out what holds a copy to the output's end, or to its segment's start: it must go red.
"""
import argparse
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests/flipper")]
import ffcode              # noqa: E402
import ffunz86 as U        # noqa: E402

STUB = """
    cpu 8086
    org 0
[map symbols %s]
%%define OP_BSS 0
    call fpc_unpack
    hlt
fpk_unpack_from:
%%include "ffunz.inc"
%%include "%s"
code_end:
    align 16, db 0
os88_image_end:
    times FPK_ROOM db 0
"""
BREAKS = {"copy": ("    ja .bad\n    xchg ax, cx\n", "    xchg ax, cx\n"), "start": ("    jnc .bad\n    mov dx, di\n", "    mov dx, di\n")}
NAMES = "ffeng", "ffvga", "ffcga", "ffherc", "ffshell"


def build(broken):
    src = (ROOT / "apps/flipper/ffcode.inc").read_text()
    if broken:
        assert src.count(BREAKS[broken][0]) == 1
        src = src.replace(*BREAKS[broken])
    with tempfile.TemporaryDirectory(prefix="ffcode86-") as d:
        d = Path(d)
        (d / "x.inc").write_text(src)
        (d / "s.asm").write_text(STUB % (d / "s.map", d / "x.inc"))
        subprocess.run(["nasm", "-f", "bin", "-w+error", "-I", str(ROOT / "apps/flipper") + "/", "-o", str(d / "s.bin"), str(d / "s.asm")], check=True)
        sy = {f[2]: int(f[0], 16) for f in map(str.split, (d / "s.map").read_text().splitlines()) if len(f) == 3 and f[2] in (
            "code_end", "os88_image_end", "fpk_unpack_from")}
        return (d / "s.bin").read_bytes(), dict(sy, fpk_unpack=sy["fpk_unpack_from"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--break", dest="broken", choices=BREAKS)
    a = ap.parse_args()
    m, r, wrong, hurt, refused = U.Machine(*build(a.broken)), random.Random(12616), 0, 0, 0

    def say(what):
        nonlocal wrong
        wrong += 1
        if wrong <= 20:
            print("ffcode86: " + what)
    bodies = [(ROOT / "build" / (n + ".bin")).read_bytes() for n in NAMES]
    for i, (name, b) in enumerate(zip(NAMES, bodies)):
        z, old = ffcode.part(b, ROOT / "build", i, bodies)
        for over in (True, False):
            cf, out, did = m.run(z, len(b), over=over)
            if cf or out != b or did:
                say("%s, %s: CF %d, %s%s" % (name, "over itself" if over else "apart", cf, "right" if out == b else "WRONG", ", " + did if did else ""))
        if old:
            continue
        for over in (True, False):
            for _ in range(40):
                for what, y, size in U.damaged(z, len(b), r):
                    if over and len(y) > size or y[0] != 1 or int.from_bytes(y[1:3], "little") < len(y):
                        continue                    # (another kind of stream, or one with a second half)
                    cf, out, did = m.run(y, size, over=over)
                    hurt += 1
                    refused += cf
                    if did:
                        say("%s, %s, %s: it %s" % (name, what, "over itself" if over else "apart", did))
    print("ffcode86: %d parts whole, both ways; %d damaged streams (%d refused): %s" % (len(NAMES), hurt, refused, "%d WRONG" % wrong if wrong else "right"))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
