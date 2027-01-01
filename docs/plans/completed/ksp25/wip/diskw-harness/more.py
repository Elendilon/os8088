"""dskw_flush_x (reachable ranges), dskw_commit, dskw_ent_store, dskw_find,
dskw_name83, dskw_dotents, dskw_dfree_x, dskw_gate: base against tip."""
import sys, random, struct, hashlib
from harness import *
import fat

def t_flush_reach(kern, tip="t1"):
    b, t = pair(kern, tip); rng = random.Random(11); bad = 0; n = 0
    if b.has("dsk_fatw0h"): print(kern, "flush: FAT32 arm unchanged"); return 0
    for i in range(4000):
        w0 = rng.choice([0xFFFF, 0, 0, 1, 7, 60, 200]); wn = rng.choice([9, 9, 2, 1, 5])
        d0 = rng.choice([0xFFFF, 0, 1, 7, 8, 59, 60, 61, 68, 69, 70, 199, 200, 208, 209, rng.randrange(0, 260)])
        d1 = 0 if d0 == 0xFFFF else d0 + rng.choice([0, 0, 1, 2, 7, 8, 9, 10, rng.randrange(0, 30)])
        nf = rng.choice([1, 2, 2]); fail = rng.choice([None, None, None, 0, 1]); io = rng.choice([3, 0x10])
        out = []
        for k in (b, t):
            k.reset(); c = {"i": 0}
            def wr(k):
                f = (fail == c["i"]); c["i"] += 1
                k.trace.append(("wr", k.r("ax"), k.r("cx"), k.r("es"), k.r("bx"), f))
                if f: k.wb("dsk_ioerr", io)
                k.setf(cf=f)
            k.stub("disk_write_x", wr)
            k.ww("dsk_fatw0", w0); k.ww("dsk_fatwn", wn); k.ww("dsk_fatd0", d0); k.ww("dsk_fatd1", d1)
            k.ww("dsk_fatlba", 17); k.ww("dsk_fatsz", 300); k.wb("dsk_nfats", nf); k.ww("dsk_fatseg", 0x7000)
            k.run("dskw_flush_x", ax=0x1234, bx=0x1111, cx=0x2222, dx=0x3333, si=0x4444, di=0x5555, es=0x6666)
            out.append(dict(tr=list(k.trace), cf=k.cf(), ax=k.r("ax"), sp=k.r("sp") - k.sp0,
                            regs=tuple(k.r(x) for x in ("bx", "cx", "dx", "si", "di", "es")),
                            d0=k.rw("dsk_fatd0"), d1=k.rw("dsk_fatd1"), w0=k.rw("dsk_fatw0")))
        n += 1
        if out[0] != out[1]:
            bad += 1
            if bad <= 2: print("DIFF flush", w0, wn, d0, d1, nf, fail, "\n ", out[0], "\n ", out[1])
    print("%s dskw_flush_x, bottom <= top: %d cases, %d DIFFERENCES" % (kern, n, bad)); return bad

def t_commit(kern, tip="t1", poke=None):
    b, t = pair(kern, tip); rng = random.Random(13); bad = 0; n = 0
    for i in range(1500):
        new = rng.choice([0, 1]); isdir = rng.choice([0, 0, 1]) if new else 0
        sysw = rng.choice([0, 0, 1, 2]); raw = bytes(rng.getrandbits(8) for _ in range(32))
        ln = rng.choice([0, 1, 4, 5, 8, 9, 600, rng.getrandbits(16)]); lnhi = rng.choice([0, 0, 0, 1])
        first = rng.getrandbits(16); n83 = bytes(rng.choice(b"ABCXYZ019 ") for _ in range(11))
        hdr = rng.choice([b"CZ\x00\x00\x34\x12\x01\x00", b"CZ\x01\x00\x00\x80\x00\x00", b"CZ\x07\x00\x00\x00\x00\x00", bytes(rng.getrandbits(8) for _ in range(8))])
        fend = rng.choice([0, 1]); src = rng.choice([0, 3, 15])
        out = []
        for k in (b, t):
            k.reset()
            if poke and k is t: k.uc.mem_write(k.lin(poke[0]) + poke[1], bytes(poke[2]))
            k.stub("cw_clk_snapshot", None, far=True)
            k.stub("mega_kaimf", None, far=True)
            def es(k):
                k.trace.append(("store", k.rb("dskw_raw", 32).hex(), k.rb("dskw_zapnext")[0],
                                k.rw("dskw_dsec"), k.rw("dskw_doff"), k.rb("dskw_isdir")[0]))
                k.w("ax", 0); k.setf(cf=0)
            k.stub("dskw_ent_store", es)
            for nm, v in (("clk_sn_hour", 13), ("clk_sn_min", 37), ("clk_sn_sec", 58), ("clk_sn_mon", 11), ("clk_sn_day", 29)):
                k.wb(nm, v)
            k.ww("clk_sn_year", 2026)
            k.wb("dskw_new", new); k.wb("dskw_isdir", isdir); k.wb("dskw_raw", raw); k.wb("dskw_n83", n83)
            if k.has("dskw_syswr"): k.wb("dskw_syswr", sysw)
            k.ww("dskw_len", ln); k.ww("dskw_lenhi", lnhi); k.ww("dskw_first", first)
            k.ww("dskw_fsec", 0x0123); k.ww("dskw_foff", 0x40, k.off("dskw_foff") - k.off("dskw_fsec") if False else 0)
            k.ww("dskw_foff", 0x40); k.wb("dskw_fend", fend); k.ww("dskw_dsec", 0x0777); k.ww("dskw_doff", 0x60)
            k.wb("dskw_zapnext", 1)
            k.ww("dskw_seg", 0x7000); k.ww("dskw_src", src)
            if k.has("dskw_czsrc"): k.ww("dskw_czsrc", src)
            if k.has("dsk_fattype"): k.wb("dsk_fattype", 0)
            k.wmem(0x7000, src, hdr)
            k.run("dskw_commit", bx=0x1111, cx=0x2222, dx=0x3333, si=0x4444, di=0x5555, es=0x6666)
            o = dict(tr=list(k.trace), cf=k.cf(), sp=k.r("sp") - k.sp0,
                     regs=tuple(k.r(x) for x in ("bx", "cx", "dx", "si", "di", "es")))
            if not k.has("dskw_dirb"): o["isdir"] = k.rb("dskw_isdir")[0]   # kern_small leaves the flag
            else: o["isdir"] = k.rb("dskw_isdir")[0]
            out.append(o)
        n += 1
        if out[0] != out[1]:
            bad += 1
            if bad <= 2: print("DIFF commit", new, isdir, sysw, "\n ", out[0], "\n ", out[1])
    print("%s dskw_commit: %d cases, %d DIFFERENCES" % (kern, n, bad)); return bad

def t_entstore(kern, tip="t1"):
    b, t = pair(kern, tip); rng = random.Random(17); bad = 0; n = 0
    ents = ["dskw_ent_store"] + (["dskw_ent_tail"] if b.has("dskw_ent_tail") else [])
    for i in range(1200):
        ent = rng.choice(ents); doff = rng.randrange(0, 16) * 32; zap = rng.choice([0, 1, 1])
        raw = bytes(rng.getrandbits(8) for _ in range(32)); sec = bytes(rng.getrandbits(8) | 1 for _ in range(512))
        rfail = rng.random() < .08; wfail = rng.random() < .08
        out = []
        for k in (b, t):
            k.reset()
            def rd(k):
                k.trace.append(("rd",)); 
                if not rfail: k.wmem(k.LS, k.off("dsk_secbuf"), sec)
                else: k.wb("dsk_ioerr", 0x10)
                k.setf(cf=rfail)
            def wr(k):
                k.trace.append(("wr", hashlib.md5(k.mem(k.LS, k.off("dsk_secbuf"), 512)).hexdigest()))
                if wfail: k.wb("dsk_ioerr", 3)
                k.setf(cf=wfail)
            for s in ("dsk_rd1p_x", "dsk_rd1_x"): k.stub(s, rd)
            for s in ("dsk_wr1p_x", "dsk_wr1_x"): k.stub(s, wr)
            k.wb("dskw_raw", raw); k.ww("dskw_doff", doff); k.wb("dskw_zapnext", zap); k.ww("dskw_dsec", 0x222)
            k.wmem(k.LS, k.off("dsk_secbuf") + 512, b"\x5A" * 64)
            k.run(ent, bx=0x1111, cx=0x2222, dx=0x3333, si=0x4444, di=0x5555, es=0x6666)
            o = dict(tr=list(k.trace), cf=k.cf(), sp=k.r("sp") - k.sp0,
                     regs=tuple(k.r(x) for x in ("bx", "cx", "dx", "si", "di", "es")),
                     past=k.mem(k.LS, k.off("dsk_secbuf") + 512, 64).hex())
            if o["cf"]: o["ax"] = k.r("ax")
            out.append(o)
        n += 1
        if out[0] != out[1]:
            bad += 1
            if bad <= 2: print("DIFF entstore", ent, doff, zap, "\n ", out[0], "\n ", out[1])
    print("%s dskw_ent_store/tail: %d cases, %d DIFFERENCES" % (kern, n, bad)); return bad

def t_find(kern, tip="t1"):
    b, t = pair(kern, tip); rng = random.Random(19); bad = 0; n = 0
    def mk(rng, target):
        s = bytearray()
        for e in range(16):
            r = rng.random()
            if r < .12: ent = bytearray(32)
            elif r < .3: ent = bytearray(rng.getrandbits(8) for _ in range(32)); ent[0] = 0xE5
            elif r < .4: ent = bytearray(rng.getrandbits(8) for _ in range(32)); ent[11] = 0x0F; ent[0] = 0x41
            elif r < .5: ent = bytearray(target + bytes(rng.getrandbits(8) for _ in range(21)))
            else:
                ent = bytearray(rng.getrandbits(8) for _ in range(32))
                if ent[0] in (0, 0xE5): ent[0] = 0x42
            s += ent
        return bytes(s)
    for i in range(1500):
        target = bytes(rng.choice(b"ABC ") for _ in range(11)); ns = rng.randrange(0, 4)
        secs = [mk(rng, target) for _ in range(ns)]; endfail = rng.random() < .1
        out = []
        for k in (b, t):
            k.reset(); c = {"i": 0}
            k.stub("dsk_dirw_cwd", None); k.stub("dsk_dirw_start_x", None)
            def get(k):
                j = c["i"]; c["i"] += 1
                if j >= len(secs):
                    k.setf(cf=1, zf=0 if endfail else 1)
                    if endfail: k.wb("dsk_ioerr", 0x10)
                    return
                k.wmem(k.LS, k.off("dsk_secbuf"), secs[j]); k.w("ax", 0x300 + j)
                if k.has("dsk_c2hi"): k.ww("dsk_c2hi", 0x0002)
                k.setf(cf=0)
            k.stub("dsk_dirw_get_x", get)
            k.wb("dskw_n83", target); k.wb("dskw_raw", bytes(32)); k.wb("dskw_fend", 9)
            k.run("dskw_find", bx=0x1111, cx=0x2222, dx=0x3333, si=0x4444, di=0x5555, es=0x6666)
            lb = k.off("dskw_doff") - k.off("dskw_dsec")
            o = dict(cf=k.cf(), ax=k.r("ax") if k.cf() else None, sp=k.r("sp") - k.sp0,
                     regs=tuple(k.r(x) for x in ("bx", "cx", "dx", "si", "di", "es")),
                     f=k.rb("dskw_fsec", lb + 2).hex(), fend=k.rb("dskw_fend")[0],
                     d=k.rb("dskw_dsec", lb + 2).hex() if not k.cf() else None,
                     raw=k.rb("dskw_raw", 32).hex() if not k.cf() else None, calls=c["i"])
            out.append(o)
        n += 1
        if out[0] != out[1]:
            bad += 1
            if bad <= 2: print("DIFF find\n ", out[0], "\n ", out[1])
    print("%s dskw_find: %d cases, %d DIFFERENCES" % (kern, n, bad)); return bad

def t_name(kern, tip="t1"):
    b, t = pair(kern, tip); rng = random.Random(23); bad = 0; n = 0
    al = "ABCabc019.$%'-_@~`!(){}^#& *?/\\:;+,=[]\x7f\x01"
    names = ["", ".", "..", "A", "A.", ".TXT", "A..B", "ABCDEFGH.TXT", "ABCDEFGHI.TXT", "A.TXTX", "a.b.c", "KERNEL.SYS", "READ ME.TXT"]
    names += ["".join(rng.choice(al) for _ in range(rng.randrange(0, 14))) for _ in range(2500)]
    for nm in names:
        out = []
        for k in (b, t):
            k.wmem(k.KS, 0xF000, nm.encode("latin1") + b"\0"); k.wmem(k.KS, 0xF100, b"\xEE" * 16)
            k.run("dskw_name83", si=0xF000, di=0xF100, ax=0x1234, bx=0x1111, cx=0x2222, dx=0x3333, bp=0x7777)
            out.append((k.cf(), k.mem(k.KS, 0xF100, 16).hex() if not k.cf() else None, k.r("sp") - k.sp0,
                        tuple(k.r(x) for x in ("ax", "bx", "cx", "dx", "si", "di", "bp"))))
        n += 1
        if out[0] != out[1]:
            bad += 1
            if bad <= 3: print("DIFF name83", repr(nm), out)
    for al_ in range(256):
        out = []
        for k in (b, t):
            k.run("dskw_char_x", ax=al_ | 0x5500, si=0x4444)
            out.append((k.cf(), k.r("ax") if not k.cf() else None, k.r("si"), k.r("sp") - k.sp0))
        n += 1
        if out[0] != out[1]: bad += 1; print("DIFF char", al_, out)
    print("%s dskw_name83 / dskw_char_x: %d cases, %d DIFFERENCES" % (kern, n, bad)); return bad

def t_dotents(kern, tip="t1"):
    b, t = pair(kern, tip); rng = random.Random(29); bad = 0; n = 0
    for i in range(300):
        first = rng.getrandbits(16); cwd = rng.choice([0, rng.getrandbits(16)]); ft = rng.choice([0, 1, 2]) if b.has("dsk_f32_ent") else 0
        fh = rng.getrandbits(12); ch = rng.choice([0, rng.getrandbits(12)]); rc = rng.choice([cwd, 2]); rch = rng.choice([ch, 0])
        out = []
        for k in (b, t):
            k.reset(); k.stub("cw_clk_snapshot", None, far=True)
            for nm, v in (("clk_sn_hour", 7), ("clk_sn_min", i % 60), ("clk_sn_sec", 31), ("clk_sn_mon", 2), ("clk_sn_day", 9)):
                k.wb(nm, v)
            k.ww("clk_sn_year", 1999); k.ww("dskw_first", first); k.ww("dsk_cwd", cwd)
            if k.has("dsk_f32_ent"):
                k.wb("dsk_fattype", ft); k.ww("dskw_first", fh, 2); k.ww("dsk_cwd", ch, 2); k.ww("dsk_rclus", rc); k.ww("dsk_rclus", rch, 2)
            k.wmem(k.LS, k.off("dsk_secbuf"), b"\xCC" * 512)
            k.run("dskw_dotents", bx=0x1111, bp=0x7777, es=0x6666)
            out.append((k.mem(k.LS, k.off("dsk_secbuf"), 512).hex(), k.r("es") == k.LS, k.r("bp"), k.r("sp") - k.sp0, k.r("ds")))
        n += 1
        if out[0] != out[1]:
            bad += 1
            if bad <= 2: print("DIFF dotents", out[0][0][:140], "\n            ", out[1][0][:140])
    print("%s dskw_dotents: %d cases, %d DIFFERENCES (the sector, ES, BP, DS)" % (kern, n, bad)); return bad

def t_dfree(kern, tip="t1"):
    b, t = pair(kern, tip); rng = random.Random(31); bad = 0; n = 0
    for i in range(1500):
        free = rng.choice([0, 1, 2, 0xFFFF, rng.getrandbits(16)]); spc = rng.choice([1, 2, 4, 8, 16, 32, 64]); fail = rng.random() < .1
        ch = rng.choice([0, 0, 1, 0x80, rng.getrandbits(12)]); ft = rng.choice([0, 1, 2]) if b.has("dsk_f32_ent") else 0
        out = []
        for k in (b, t):
            k.reset()
            def fc(k): k.w("ax", free); k.setf(cf=fail)
            k.stub("dsk_free_clus_x", fc)
            k.wb("dsk_spc", spc)
            if k.has("dsk_f32_ent"): k.wb("dsk_fattype", ft); k.ww("dsk_ch", ch)
            k.run("dskw_dfree_x", bx=0x1111, cx=0x2222, dx=0x3333)
            o = (k.cf(), k.r("ax"), k.r("cx"), k.r("sp") - k.sp0) + (() if k.cf() else (k.r("dx"), k.r("bx")))
            out.append(o)
        n += 1
        if out[0] != out[1]:
            bad += 1
            if bad <= 2: print("DIFF dfree", free, spc, fail, out)
    print("%s dskw_dfree_x: %d cases, %d DIFFERENCES" % (kern, n, bad)); return bad

NG = 300
def t_gate(kern, tip="t1"):
    """a body that calls dskw_gate (or dskw_mounted / dskw_dirb): where does it
    come out, with what?"""
    b, t = pair(kern, tip); rng = random.Random(37); bad = 0; n = 0
    ents = ["dskw_gate", "dskw_mounted", "dskw_gate83"]
    names = ["FILE.TXT", "BAD NAME", "", "A.B", "X*.Y", "LONGNAME9.T"]
    for i in range(NG):
        ent = rng.choice(ents); mnt = rng.choice([0, 1, 1, 1]); vk = rng.choice([0, 1, 2, 3]); nm = rng.choice(names)
        held = rng.choice([0, 1]); fsf = rng.choice([0, 1])
        out = []
        for k in (b, t):
            k.reset()
            k.stub("dws_gate", lambda k: k.trace.append(("dws_gate",)))
            def fsop(k):
                k.trace.append(("fsop", k.r("bp"), k.r("si"))); k.w("ax", 5 if fsf else 0); k.setf(cf=fsf)
            k.stub("dskw_fsop", fsop)
            k.wb("dsk_mntok", mnt)
            if k.has("dsk_vkind"): k.wb("dsk_vkind", vk)
            k.wmem(k.KS, 0xF000, nm.encode() + b"\0"); k.wb("dskw_n83", b"\x11" * 11)
            # the BODY: `call <ent>` then a HLT the harness reads as "came back"
            body = 0x0020
            tgt = k.off(ent); rel = (tgt - (body + 3)) & 0xFFFF
            k.wmem(k.CS, body, bytes([0xE8, rel & 0xFF, rel >> 8, 0xF4]))
            back = {"v": False}
            def cameback(k): back["v"] = True; return None
            k.stubs[k.CS * 16 + body + 3] = ("body-continues", cameback, False)
            # run the body itself: entry by address
            k.sym["__body"] = (".cold", body)
            k.run("__body", ax=0x0077, si=0xF000, di=0x4444, bp=0x5555, bx=0x1111, cx=0x2222, dx=0x3333)
            o = dict(tr=list(k.trace), back=back["v"], sp=k.r("sp") - k.sp0)
            if back["v"]:
                o.update(zf=k.zf() if ent == "dskw_mounted" else None,
                         n83=k.rb("dskw_n83", 11).hex() if ent != "dskw_mounted" else None,
                         di=(k.r("di") == k.off("dskw_n83")) if ent != "dskw_mounted" else k.r("di"),
                         ax=k.r("ax") if ent == "dskw_mounted" else None)
            else:
                o.update(cf=k.cf(), ax=k.r("ax"))
            o["regs"] = tuple(k.r(x) for x in ("bx", "cx", "dx", "si"))
            out.append(o)
        n += 1
        if out[0] != out[1]:
            bad += 1
            if bad <= 3: print("DIFF gate", ent, mnt, vk, repr(nm), "\n ", out[0], "\n ", out[1])
    print("%s dskw_gate / dskw_mounted / dskw_gate83 from a body: %d cases, %d DIFFERENCES" % (kern, n, bad)); return bad

if __name__ == "__main__":
    kern = sys.argv[1]; which = sys.argv[2:] or ["flush", "commit", "entstore", "find", "name", "dotents", "dfree", "gate"]
    f = dict(flush=t_flush_reach, commit=t_commit, entstore=t_entstore, find=t_find, name=t_name, dotents=t_dotents, dfree=t_dfree, gate=t_gate)
    r = sum(f[w](kern) for w in which)
    sys.exit(1 if r else 0)
