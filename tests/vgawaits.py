#!/usr/bin/env python3
"""MartyPC's VGA CHARGES THE WAIT STATES ITS MACHINE ASKS FOR, and none unasked.

    python3 tests/vgawaits.py

tools/martypc/patches/20-vga-wait-states.patch. A bare machine code program,
before the BIOS has run (so with no DRAM refresh to blur it), moves 1,000
bytes in and out of video memory by each of the shapes a program uses, and
every span between two breakpoints is counted in guest clocks:

 - on a machine that asks for nothing each span is, TO THE CLOCK, what it was
   before the patch: the last figure of each SPAN was read off that build;
 - on a twin each span is dearer by the card's clocks times the bytes the
   processor moved over that bus, a word being two; RAM, and the window the
   mode has not set (B8000 while the planes are at A0000), are not;
 - the names, $OS88_VGA_WAITS and the figures the card itself reports agree.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import os88marty                                             # noqa: E402

IMG = "build/os8088-360.img"            # never booted: launch wants a disk
BASE = "os8088_xt_vga"
AT = 0x10000                            # 1000:0000, the program's segment

# clocks a byte (read, written): vga_waits.rs, said again on purpose
CARDS = {"pvga1a": (2, 2), "oti037c": (6, 6), "et4000": (5, 3)}

# span -> (bytes read from, bytes written to the card, clocks on the plain
# machine as the build BEFORE the patch counted them)
SPANS = [
    ("rep stosb to the card",       0, 1000, 10046),
    ("rep stosw to the card",       0, 1000, 7053),
    ("rep lodsb from the card",  1000,    0, 13043),
    ("rep movsw RAM to the card",   0, 1000, 12552),
    ("rep movsb card to card",   1000, 1000, 17044),
    ("rep stosb to RAM",            0,    0, 10049),
    ("rep stosb to B8000",          0,    0, 10047),
]

SRC = """
cpu 8086
org 0
%macro outp 2
    mov dx, %1
    mov ax, %2
    out dx, ax
%endmacro
%macro span 1
s%1:                                    ; a breakpoint: the queue is empty
    jmp short %%on                      ; past the jump on every machine
%%on:
    mov cx, 1000
%endmacro
    cli
    cld
    mov dx, 3C2h
    mov al, 63h                         ; the card's memory enabled
    out dx, al
    outp 3CEh, 0506h                    ; graphics, 64KB at A0000
    mov bx, 0A000h
    mov bp, 02000h                      ; RAM nothing else holds
    mov ds, bp
    mov es, bx
    xor si, si
    xor di, di
span 0
    rep stosb
span 1
    shr cx, 1
    rep stosw
    mov ds, bx
span 2
    rep lodsb
    mov ds, bp
span 3
    shr cx, 1
    rep movsw
    mov ds, bx
span 4
    rep movsb
    mov es, bp
span 5
    rep stosb
    mov ax, 0B800h
    mov es, ax
span 6
    rep stosb
s7: jmp short $
align 2
    dw s0, s1, s2, s3, s4, s5, s6, s7
"""


def assemble():
    with tempfile.TemporaryDirectory() as d:
        asm, out = os.path.join(d, "w.asm"), os.path.join(d, "w.bin")
        with open(asm, "w") as f:
            f.write(SRC)
        subprocess.run(["nasm", "-f", "bin", "-w+error", asm, "-o", out],
                       check=True)
        with open(out, "rb") as f:
            code = f.read()
    n = len(SPANS) + 1
    at = [int.from_bytes(code[i:i + 2], "little")
          for i in range(len(code) - 2 * n, len(code), 2)]
    return code, at


def clocks(machine, code, at):
    """(the machine's card as it reports itself, the clocks of each span)"""
    with os88marty.launch(IMG, machine=machine, boot=False) as m:
        card = m.cards()[0]
        m.write(AT, code)
        m.cmd(cmd="park", cs=AT >> 4, ip=0)
        m.breakpoints([{"type": "exec", "addr": AT + a} for a in at])
        t = []
        for a in at:
            m.run()
            if m.wait_stop(20) is None:
                raise SystemExit("FAIL: %s never reached +%04X" % (machine, a))
            t.append(int(m.status()["cycles"]))
    return card, [b - a for a, b in zip(t, t[1:])]


def main():
    bad = []
    code, at = assemble()
    card, plain = clocks(BASE, code, at)
    if "--plain" in sys.argv:           # how the figures were read off a build
        print(plain)                    # without the patch ($OS88_MARTY_BIN)
        return
    print("%s: %s" % (BASE, plain))
    if (card.get("read_wait_ticks"), card.get("write_wait_ticks")) != (0, 0):
        bad.append("%s holds the bus: %s" % (BASE, card))
    for (what, _r, _w, was), got in zip(SPANS, plain):
        if got != was:
            bad.append("%s, no waits asked: %s is %d clocks, was %s before "
                       "the patch" % (BASE, what, got, was))
    for name, (r, w) in CARDS.items():
        # through the switch, so the name and the variable are one check
        os.environ["OS88_VGA_WAITS"] = name
        try:
            twin = os88marty.waited(BASE)
            if twin != "%s_%s" % (BASE, name):
                bad.append("$OS88_VGA_WAITS=%s makes %s of %s"
                           % (name, twin, BASE))
            card, got = clocks(BASE, code, at)
        finally:
            del os.environ["OS88_VGA_WAITS"]
        print("%s: %s" % (twin, [g - p for g, p in zip(got, plain)]))
        # three system ticks to a clock at 4.77 MHz
        said = (card.get("read_wait_ticks"), card.get("write_wait_ticks"))
        if said != (3 * r, 3 * w):
            bad.append("%s says it holds %s ticks, not %s"
                       % (twin, said, (3 * r, 3 * w)))
        for (what, nr, nw, _), g, p in zip(SPANS, got, plain):
            if g - p != nr * r + nw * w:
                bad.append("%s: %s is %d clocks dearer, not %d"
                           % (twin, what, g - p, nr * r + nw * w))
    for b in bad:
        print("FAIL: " + b)
    print("vgawaits: %s" % ("FAILED" if bad else "ok"))
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
