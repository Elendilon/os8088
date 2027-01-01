from common import *
kb, kt = kerns()
mb, mt = Machine(kb), Machine(kt)
rnd = random.Random(1)
n = 0
for it in range(300):
    ln = rnd.choice([2, 4, 6, 64, 1000, 4096, 0x8000, 0xFFFE, rnd.randrange(2, 0xFFFF) & ~1])
    src = 0x100000 + rnd.randrange(0, 0x40000)
    d = rnd.choice([0, 1])
    # overlapping or not
    dst = src + rnd.choice([-1, 1]) * rnd.randrange(0, 0x30000) if rnd.random() < 0.7 else 0x180000 + rnd.randrange(0, 0x1000)
    dst = max(dst, 0x100000)
    fill = bytes(rnd.randrange(256) for _ in range(0x1000)) * 0x80     # 512KB of noise
    outs = []
    for m in (mb, mt):
        m.wr(0x100000, fill)
        m.wr(GDT_LIN, m.gdt0)
        m.w16("mega_xsrc", src & 0xFFFF); m.w16("mega_xsrc", src >> 16, 2)
        m.w16("mega_xdst", dst & 0xFFFF); m.w16("mega_xdst", dst >> 16, 2)
        entry = "mx_lcopy.go" if d is not None else "mx_lcopy"
        fl = 0x202 | (d if rnd is None else d)
        bp = 0x1234
        r = m.call("mx_lcopy.go", dict(cx=ln, fl=0x202 | d, bp=bp, es=m.k.c["MEGA_SEL_MXT"]))
        mem = m.rd(0x100000, 0x80000)
        outs.append((r["ds"], r["es"], r["bp"], cf(r), r["fl"] & 0x400, r["sp"], mem, m.icount))
    a, b = outs
    if a[:7] != b[:7]:
        print("DIFF", it, ln, hex(src), hex(dst), d, a[:6], b[:6]); sys.exit(1)
    assert a[2] == 0x1234 and a[3] == 0 and a[4] == 0
    n += 1
print("mx_lcopy.go: %d cases identical (regs DS ES BP, CF=0, DF=0, 512KB of memory); ins base %d tip %d (last case)" % (n, a[7], b[7]))
# plain entry
for m in (mb, mt):
    m.wr(0x100000, bytes(range(256)) * 16)
    m.w16("mega_xsrc", 0); m.w16("mega_xsrc", 0x10, 2)
    m.w16("mega_xdst", 0x800); m.w16("mega_xdst", 0x10, 2)
    r = m.call("mx_lcopy", dict(cx=0x100, fl=0x203))
    assert m.rd(0x100800, 0x100) == bytes(range(256)), "fwd"
    print("mx_lcopy (CF=1 in, the plain entry clears it): ok, ins", m.icount)
