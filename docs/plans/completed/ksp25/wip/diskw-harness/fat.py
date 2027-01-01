"""dskw_setfat, dskw_flush_x, dskw_clbytes, dskw_pmask, dws_hmine, dskw_runadd's
cap: base against tip."""
import sys, random, struct, hashlib
from harness import *

def t_setfat(kern, tip="t1", n=4000, poke=None):
    b, t = pair(kern, tip); rng = random.Random(3); bad = 0
    FSEG = 0x7000
    for i in range(n):
        ft = rng.choice([0, 0, 1]) if not b.has("dsk_f32_ent") else rng.choice([0, 0, 1])
        clus = rng.choice([0, 1, 2, 3, rng.randrange(2, 4000), 0xFFFF, 4001, 4000])
        val = rng.choice([0, 0xFFFF, 0x0FFF, rng.getrandbits(16)])
        ofs = rng.choice([0, 1, 510, 511, 512, 1022, 1023, 1024, rng.randrange(0, 4600)])
        if ft == 1: ofs &= ~1
        w0 = rng.choice([0, 1, 5, 64]); d0 = rng.choice([0xFFFF, 0xFFFF, 0, 3, 6, 70]); d1 = 0 if d0 == 0xFFFF else d0 + rng.choice([0, 0, 1, 2])
        ofsfail = rng.random() < .05
        fcvol = rng.choice([0, 1, 2]); drv = rng.choice([0, 1]); fcnt = rng.getrandbits(16)
        fat = bytes(rng.getrandbits(8) for _ in range(5200)) if rng.random() < .7 else bytes(5200)
        out = []
        for k in (b, t):
            k.reset()
            if poke and k is t: k.uc.mem_write(k.lin(poke[0]) + poke[1], bytes(poke[2]))
            def fo(k):
                k.trace.append(("ofs", k.r("ax")))
                k.w("bx", ofs); k.w("dx", w0 + (ofs >> 9)); k.setf(cf=ofsfail)
            k.stub("dsk_fat_ofs_x", fo)
            k.wb("dsk_fattype", ft); k.ww("dsk_maxclus", 4000); k.ww("dsk_fatseg", FSEG)
            k.ww("dsk_fatw0", w0); k.ww("dsk_fatd0", d0); k.ww("dsk_fatd1", d1)
            if k.has("dsk_fcvol"): k.wb("dsk_fcvol", fcvol); k.wb("disk_drive", drv); k.ww("dsk_fcnt", fcnt)
            if k.has("dsk_maxclus") and k.has("dsk_f32_ent"): k.ww("dsk_maxclus", 0, 2)
            k.wmem(FSEG, 0, fat)
            regs = dict(ax=clus, dx=val, bx=0x1111, cx=0x2222, si=0x3333, di=0x4444, bp=0x5555, es=0x6666)
            k.run("dskw_setfat", **regs)
            o = dict(tr=list(k.trace), cf=k.cf(), sp=k.r("sp") - k.sp0,
                     regs=tuple(k.r(x) for x in ("ax", "bx", "cx", "dx", "si", "di", "bp", "es")),
                     d0=k.rw("dsk_fatd0"), d1=k.rw("dsk_fatd1"), fat=hashlib.md5(k.mem(FSEG, 0, 5200)).hexdigest())
            if k.has("dsk_fcvol"): o["fcnt"] = k.rw("dsk_fcnt")
            out.append(o)
        if out[0] != out[1]:
            bad += 1
            if bad <= 2: print("DIFF setfat", ft, clus, hex(val), ofs, w0, d0, d1, "\n ", out[0], "\n ", out[1])
    print("%s dskw_setfat: %d cases, %d DIFFERENCES" % (kern, n, bad)); return bad

def t_flush(kern, tip="t1", n=3000, poke=None):
    b, t = pair(kern, tip); rng = random.Random(5); bad = 0
    if b.has("dsk_fatw0h"):
        print("%s dskw_flush_x: the FAT32 arm is unchanged, not run" % kern); return 0
    for i in range(n):
        w0 = rng.choice([0xFFFF, 0, 0, 1, 7, 60, 200]); wn = rng.choice([9, 9, 2, 1, 5])
        d0 = rng.choice([0xFFFF, 0, 1, 7, 8, 59, 60, 61, 68, 69, 70, 199, 200, 208, 209, rng.randrange(0, 260)])
        d1 = rng.choice([0, d0 & 0xFFF, (d0 + 1) & 0xFFF, (d0 + 2) & 0xFFF, (d0 + 8) & 0xFFF, (d0 + 9) & 0xFFF, rng.randrange(0, 260)])
        if d0 != 0xFFFF and d1 < d0 and rng.random() < .9: d1 = d0   # the invariant: d0 <= d1 on a dirty range
        nf = rng.choice([1, 2, 2]); fail = rng.choice([None, None, None, 0, 1])
        out = []
        for k in (b, t):
            k.reset()
            if poke and k is t: k.uc.mem_write(k.lin(poke[0]) + poke[1], bytes(poke[2]))
            c = {"i": 0}
            def wr(k):
                f = (fail == c["i"]); c["i"] += 1
                k.trace.append(("wr", k.r("ax"), k.r("cx"), k.r("es"), k.r("bx"), f))
                if f: k.wb("dsk_ioerr", rng_io)
                k.setf(cf=f)
            rng_io = 0x03 if (i & 1) else 0x10
            k.stub("disk_write_x", wr)
            k.ww("dsk_fatw0", w0); k.ww("dsk_fatwn", wn); k.ww("dsk_fatd0", d0); k.ww("dsk_fatd1", d1)
            k.ww("dsk_fatlba", 17); k.ww("dsk_fatsz", 300); k.wb("dsk_nfats", nf); k.ww("dsk_fatseg", 0x7000)
            k.run("dskw_flush_x", ax=0x1234, bx=0x1111, cx=0x2222, dx=0x3333, si=0x4444, di=0x5555, es=0x6666)
            out.append(dict(tr=list(k.trace), cf=k.cf(), ax=k.r("ax"), sp=k.r("sp") - k.sp0,
                            regs=tuple(k.r(x) for x in ("bx", "cx", "dx", "si", "di", "es")),
                            d0=k.rw("dsk_fatd0"), d1=k.rw("dsk_fatd1"), w0=k.rw("dsk_fatw0")))
        if out[0] != out[1]:
            bad += 1
            if bad <= 2: print("DIFF flush", w0, wn, d0, d1, nf, fail, "\n ", out[0], "\n ", out[1])
    print("%s dskw_flush_x: %d cases, %d DIFFERENCES" % (kern, n, bad)); return bad

def t_small(kern, tip="t1"):
    b, t = pair(kern, tip); bad = 0
    # dskw_clbytes: every spc
    for spc in range(256):
        o = []
        for k in (b, t):
            k.wb("dsk_spc", spc); k.run("dskw_clbytes", cx=0x4321, ax=0xA5A5)
            o.append((k.r("ax"), k.zf(), k.r("cx"), k.r("sp") - k.sp0))
        if o[0] != o[1]: bad += 1; print("DIFF clbytes", spc, o)
    print("%s dskw_clbytes: 256 cases, %d DIFFERENCES (AX, ZF, CX)" % (kern, bad))
    # dskw_pmask: every attribute x the writers
    if b.has("dskw_pmask"):
        bad2 = 0
        for sw in (0, 1, 2):
            for attr in range(256):
                o = []
                for k in (b, t):
                    k.reset(); k.stub("dskw_imgro", None)
                    k.wb("dskw_syswr", sw); k.wb("dskw_raw", attr, 11)
                    k.run("dskw_pmask", ax=0x7700, bx=0x1357)
                    o.append((k.r("ax") & 0xFF, k.zf(), k.r("bx"), k.r("sp") - k.sp0, k.rb("dskw_raw", 1, 11)))
                if o[0] != o[1]: bad2 += 1; print("DIFF pmask", sw, attr, o)
        print("%s dskw_pmask: 768 cases, %d DIFFERENCES (AL, ZF, BX)" % (kern, bad2)); bad += bad2
    if b.has("dws_hmine"):
        bad3 = 0
        for hd0 in (0xFFFF, 0, 1, 0xFFFE, 0x1234):
            for drv in (0, 1, 2):
                for vol in (0, 1, 2):
                    o = []
                    for k in (b, t):
                        k.ww("dws_hd0", hd0); k.wb("disk_drive", drv); k.wb("dws_vol", vol)
                        k.run("dws_hmine", ax=0x00FF)
                        o.append((k.zf(), k.r("sp") - k.sp0))
                    if o[0] != o[1]: bad3 += 1; print("DIFF hmine", hd0, drv, vol, o)
        print("%s dws_hmine: 45 cases, %d DIFFERENCES (ZF)" % (kern, bad3)); bad += bad3
    return bad

def t_runadd(kern, tip="t1", poke=None):
    b, t = pair(kern, tip); bad = 0; rng = random.Random(9); n = 0
    offs = set()
    for base in range(0, 0x10000, 512):
        for d in (-2, -1, 0, 1, 2, 255, 256, 257): offs.add((base + d) & 0xFFFF)
    offs |= {rng.randrange(0x10000) for _ in range(1200)}
    for off in sorted(offs):
        for (cx, rlen, rcap, cont) in ((200, 0, 0, 0), (3, 0, 0, 0), (5, 4, 6, 1), (5, 4, 4, 1), (2, 7, 127, 0)):
            src = off & 15; seg = 0x2000 + (off >> 4)
            o = []
            for k in (b, t):
                k.reset(); k.stub("mega_kaimf", None, far=True)
                if poke and k is t: k.uc.mem_write(k.lin(poke[0]) + poke[1], bytes(poke[2]))
                def fl(k):
                    k.trace.append(("flush", k.rw("dskw_rlba"), k.rw("dskw_rlen")))
                    adv = k.rw("dskw_rlen") * 32
                    k.ww("dskw_wseg", k.rw("dskw_wseg") + adv); k.ww("dskw_rlen", 0); k.setf(cf=0)
                k.stub("dskw_flushrun", fl)
                k.ww("dskw_wseg", seg); k.ww("dskw_src", src)
                k.ww("dskw_rlen", rlen); k.ww("dskw_rcap", rcap)
                clba = 5000
                k.ww("dskw_clba", clba); k.ww("dskw_rlba", clba - rlen if cont else 77)
                if k.off("dskw_rlen") - k.off("dskw_rlba") == 4:
                    k.ww("dskw_clba", 0, 2); k.ww("dskw_rlba", 0, 2)
                k.run("dskw_runadd", cx=cx, dx=0x7777)
                rl = k.rw("dskw_rlen")
                o.append(dict(tr=list(k.trace), cf=k.cf(), cx=k.r("cx"), dx=k.r("dx"), sp=k.r("sp") - k.sp0,
                              rlen=rl, clba=k.rw("dskw_clba"),
                              rlba=k.rw("dskw_rlba") if rl else None, rcap=k.rw("dskw_rcap") if rl else None))
            n += 1
            if o[0] != o[1]:
                bad += 1
                if bad <= 3: print("DIFF runadd off=%04X" % off, (cx, rlen, rcap, cont), "\n ", o[0], "\n ", o[1])
    print("%s dskw_runadd: %d cases over the DMA page, %d DIFFERENCES" % (kern, n, bad)); return bad

if __name__ == "__main__":
    kern = sys.argv[1]; tip = sys.argv[2] if len(sys.argv) > 2 else "t1"
    which = sys.argv[3] if len(sys.argv) > 3 else "all"
    r = 0
    if which in ("all", "setfat"): r += t_setfat(kern, tip)
    if which in ("all", "flush"): r += t_flush(kern, tip)
    if which in ("all", "small"): r += t_small(kern, tip)
    if which in ("all", "runadd"): r += t_runadd(kern, tip)
    sys.exit(1 if r else 0)
