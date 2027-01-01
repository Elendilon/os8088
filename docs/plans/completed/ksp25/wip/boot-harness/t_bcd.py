import sys; sys.path.insert(0, "/home/user/ksp25/scratch/boot")
from uc import *
BASE = "/home/user/ksp25/base/tree/build/kernel"   # base: map + kernel-full.bin? use scratch base listing instead
import os, re
# base bytes: assemble-free - take from the base tree's kernel-full.bin with its map
def span_full(mapf, binf, sec, lab):
    import uc
    pre = "/home/user/ksp25/scratch/boot/_b"
    os.system("cp %s %s.map; cp %s %s.bin" % (mapf, pre, binf, pre))
    return uc.span(pre, sec, lab)
a0, old = span_full("/home/user/ksp25/base/tree/build/kernel.map", "/home/user/ksp25/base/tree/build/kernel-full.bin", ".boot3", "clk_bcd")
a1, new = span("/home/user/ksp25/scratch/boot/big", ".boot3", "clk_bcd")
print("old %d bytes, new %d bytes" % (len(old), len(new)))
def run(code, ax, cx):
    m = M(); m.load(0x1000, 0x100, code)
    r = m.call(0x1000, 0x100, dict(ax=ax, cx=cx, bx=0x1111, dx=0x2222, si=3, di=4, bp=5, ds=0x2000, es=0x3000, flags=0x2))
    return (r["ax"], r["cx"], r["bx"], r["dx"], r["flags"] & 1, r["sp"], r["ip"])
bad = 0
for ax in range(0x10000):
    a = run(old, ax, 0xA55A); b = run(new, ax, 0xA55A)
    if a != b:
        bad += 1
        if bad < 5: print("DIFF ax=%04X old=%s new=%s" % (ax, a, b))
print("clk_bcd: %d differences over 65536 AX values" % bad)
# planted break: new with the cmc flipped to a nop must differ
brk = new.replace(b"\xF5", b"\x90")
print("planted break differs:", any(run(old, ax, 1) != run(brk, ax, 1) for ax in (0x12, 0x1A, 0xA1)))
