"""dskw_wabody (the append / write-at / truncate body) and dskw_read_at_x:
base against tip, everything below them scripted."""
import sys, random
from harness import *

def t_wab(kern, tip="t1", n=2500, poke=None):
    b, t = pair(kern, tip); rng = random.Random(41); bad = 0; kinds = {}
    for i in range(n):
        spc = rng.choice([1, 2, 4, 8, 64]); clb = spc * 512
        size = rng.choice([0, clb, 3 * clb, 3 * clb - 1, 3 * clb + 1, 5 * clb + 300, rng.randrange(0, 40 * clb), 0x20000 + 5 * clb])
        owned = (size + clb - 1) // clb * clb
        off = rng.choice([owned, owned, size, 0, clb, 2 * clb, owned - clb if owned else 0, owned + clb, clb + 7, 0xFFFF0000, rng.randrange(0, 41) * clb])
        if off < 0: off = 0
        cnt = rng.choice([0, 1, 511, 512, 513, clb, clb - 1, 2 * clb, 3 * clb + 7, rng.randrange(0, 0x8000)])
        if kern == "small": off = 0xFFFF0000
        flg = rng.choice([0, 0, 0x80, 0x81, 0xC0, 0xC1])
        sysw = rng.choice([0, 0, 2]); attr = rng.choice([0x20] * 9 + [0x01, 0x10, 0x06, 0x07])
        clus = rng.choice([0, 5, 9]) if size else rng.choice([0, 5])
        fails = {k_: rng.random() < .07 for k_ in ("next", "chain", "wdata", "setfat", "flush", "ent")}
        chal = rng.choice([1, 2]); nextfail_at = rng.randrange(0, 6); hold = rng.choice([0, 1])
        out = []
        for k in (b, t):
            k.reset(); tr = k.trace
            if poke and k is t: k.uc.mem_write(k.lin(poke[0]) + poke[1], bytes(poke[2]))
            k.stub("dskw_mounted", lambda k: k.setf(cf=0, zf=0))
            k.stub("dskw_gate83"); k.stub("dskw_imgro"); k.stub("ct_fpg_begin"); k.stub("dskw_sync_x")
            k.stub("mega_kaimf", None, far=True)
            k.stub("dskw_find", lambda k: k.setf(cf=0))
            k.stub("dws_load", lambda k: tr.append(("dws_load",)))
            k.stub("dws_hlose", lambda k: tr.append(("hlose",)))
            k.stub("dskw_refat", lambda k: tr.append(("refat",)))
            c = {"n": 0}
            def nxt(k):
                j = c["n"]; c["n"] += 1
                f = fails["next"] and j == nextfail_at
                tr.append(("next", k.r("ax"), f))
                if not f: k.w("ax", k.r("ax") + 1)
                k.setf(cf=f)
            k.stub("dsk_next_clus_x", nxt)
            def chain(k):
                tr.append(("chain", k.r("ax"), k.r("dx"), k.r("bx"), k.r("es"), k.rb("dsk_chwr")[0]))
                if fails["chain"]: k.w("ax", (k.r("ax") & 0xFF00) | chal); k.wb("dsk_ioerr", 3)
                k.setf(cf=fails["chain"])
            k.stub("dsk_read_chain_x", chain)
            def wdata(k):
                tr.append(("wdata", k.rw("dskw_rem"), k.rw("dskw_tail"), k.rw("dskw_seg"), k.rw("dskw_src")))
                k.ww("dskw_first", 77); k.w("si", 0x9999)
                if fails["wdata"]: k.w("ax", 6)
                k.setf(cf=fails["wdata"])
            k.stub("dskw_wdata", wdata)
            def setfat(k):
                tr.append(("setfat", k.r("ax"), k.r("dx"))); k.setf(cf=fails["setfat"])
            k.stub("dskw_setfat", setfat)
            def flush(k):
                tr.append(("flush",))
                if fails["flush"]: k.w("ax", 2)
                else: k.w("ax", 0)
                k.setf(cf=fails["flush"])
            k.stub("dskw_flush_x", flush)
            def ent(k, what):
                tr.append((what, k.rb("dskw_raw", 32).hex(), k.rb("dskw_zapnext")[0]))
                if fails["ent"]: k.w("ax", 2)
                else: k.w("ax", 0)
                k.setf(cf=fails["ent"])
            k.stub("dskw_ent_store", lambda k: ent(k, "ent_store"))
            k.stub("dskw_ent_tail", lambda k: ent(k, "ent_tail"))
            k.stub("dskw_free_chain", lambda k: tr.append(("free", k.r("ax"))))
            raw = bytearray(32); raw[11] = attr
            raw[26:28] = struct.pack("<H", clus); raw[28:32] = struct.pack("<I", size)
            k.wb("dskw_raw", bytes(raw)); k.wb("dsk_spc", spc); k.ww("dsk_maxclus", 5000)
            if k.has("dsk_f32_ent"): k.ww("dsk_maxclus", 0, 2); k.wb("dsk_fattype", 1)
            k.ww("dwr_off", off & 0xFFFF); k.ww("dwr_off", off >> 16, 2)
            k.ww("dskw_len", cnt); k.ww("dskw_lenhi", 0)
            k.ww("dskw_seg", 0x7000); k.ww("dskw_src", 0x0123)
            if k.has("dws_flg"):
                k.wb("dws_flg", flg); k.wb("dws_hold", hold); k.ww("dws_last", 40)
            if k.has("dskw_syswr"): k.wb("dskw_syswr", sysw)
            k.ww("dsk_fatd0", 3); k.ww("dsk_fatd1", rng.choice([3, 4]) if False else 3 + (i & 1))
            k.wb("dsk_chwr", 0); k.ww("dsk_mgen", 100); k.wb("dskw_zapnext", 1)
            k.run("dskw_wabody", cx=cnt, dx=0, bx=0x0123, es=0x7000, si=0x4444, di=0x5555, bp=0x6666)
            o = dict(tr=list(tr), cf=k.cf(), ax=k.r("ax"), sp=k.r("sp") - k.sp0, chwr=k.rb("dsk_chwr")[0],
                     raw=k.rb("dskw_raw", 32).hex(), old=k.rw("dskw_oldclus"), end=k.rb("dwr_end", 4).hex(),
                     mgen=k.rw("dsk_mgen"))
            if k.has("dws_hold"): o["hold"] = k.rb("dws_hold")[0]; o["rec"] = k.rb("dws_rec", 16).hex()
            out.append(o)
        kind = ",".join(sorted({e[0] for e in out[0]["tr"]})) or ("refused %d" % out[0]["ax"])
        kinds[kind] = kinds.get(kind, 0) + 1
        if out[0] != out[1]:
            bad += 1
            if bad <= 2: print("DIFF wabody spc=%d size=%d off=%X cnt=%d flg=%X" % (spc, size, off, cnt, flg), "\n ", out[0], "\n ", out[1])
    print("%s dskw_wabody: %d cases, %d DIFFERENCES; paths seen: %d kinds, e.g. %s" % (kern, n, bad, len(kinds), sorted(kinds.items(), key=lambda x: -x[1])[:6]))
    return bad

def t_rat(kern, tip="t1", n=2500):
    b, t = pair(kern, tip); rng = random.Random(43); bad = 0; rd = 0
    for i in range(n):
        spc = rng.choice([1, 2, 4, 8, 64]); clb = spc * 512
        size = rng.choice([0, 1, clb, 3 * clb + 5, rng.randrange(0, 50 * clb), 0x12345 + clb, 0x30000])
        gran = clb if kern == "small" else 512
        off = rng.choice([0, gran, 2 * gran, 3 * gran, size, size + gran, 7, rng.randrange(0, 60) * gran, 0x20000])
        cap = rng.choice([gran, 2 * gran, 8 * gran, 0, 100, 0x7E00 // gran * gran])
        statfail = rng.random() < .06; nf = rng.randrange(0, 40) if rng.random() < .1 else None; cf_chain = rng.random() < .06
        out = []
        for k in (b, t):
            k.reset(); tr = k.trace; c = {"n": 0}
            def stat(k):
                if statfail: k.w("ax", 4); k.setf(cf=1); return
                k.w("bx", 300); k.w("cx", size & 0xFFFF); k.w("dx", size >> 16); k.w("ax", 0x20); k.setf(cf=0)
            k.stub("dskw_stat_x", stat)
            def nxt(k):
                j = c["n"]; c["n"] += 1
                f = (nf == j)
                if not f: k.w("ax", k.r("ax") + 1)
                k.setf(cf=f)
            k.stub("dsk_next_clus_x", nxt)
            def chain(k):
                tr.append(("chain", k.r("ax"), k.r("dx"), k.r("bx"), k.r("es"), k.rb("dsk_csk")[0] if k.has("dsk_csk") else None, c["n"]))
                k.setf(cf=cf_chain)
            k.stub("dsk_read_chain_x", chain)
            k.wb("dsk_spc", spc); k.wb("dsk_vkind", 0) if k.has("dsk_vkind") else None
            if k.has("dwr_c"): k.wb("dwr_c", bytes(24))
            if k.has("dsk_f32_ent"): k.wb("dsk_fattype", 1)
            k.ww("dsk_mgen", 100)
            if k.has("dsk_csk"): k.wb("dsk_csk", 0)
            k.run("dskw_read_at_x", ax=off & 0xFFFF, dx=off >> 16, bx=0x0444, cx=cap, si=0xF000, di=0x5555, bp=0x6666, es=0x7000)
            o = dict(tr=list(tr), cf=k.cf(), ax=k.r("ax"), dx=k.r("dx"), sp=k.r("sp") - k.sp0,
                     regs=tuple(k.r(x) for x in ("bx", "cx", "si", "di", "bp")), walk=c["n"])
            out.append(o)
        rd += len(out[0]["tr"])
        if out[0] != out[1]:
            bad += 1
            if bad <= 2: print("DIFF read_at spc=%d size=%d off=%X cap=%d" % (spc, size, off, cap), "\n ", out[0], "\n ", out[1])
    print("%s dskw_read_at_x: %d cases (%d reached the chain read), %d DIFFERENCES" % (kern, n, rd, bad)); return bad

if __name__ == "__main__":
    kern = sys.argv[1]; w = sys.argv[2:] or ["wab", "rat"]
    r = 0
    if "wab" in w: r += t_wab(kern)
    if "rat" in w: r += t_rat(kern)
    sys.exit(1 if r else 0)
