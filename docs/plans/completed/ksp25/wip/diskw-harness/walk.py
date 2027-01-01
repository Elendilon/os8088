"""The data walk: dskw_rdata and dskw_wdata, base against tip, with the disk,
the FAT and the allocator scripted. Compares the I/O trace, the answer, the
advancing cells and the caller's buffer."""
import sys, random, hashlib, struct
from harness import *

def pat(lba, n=512):
    x = (lba * 2654435761) & 0xFFFFFFFF
    return bytes(((x >> ((i & 3) * 8)) + i * 7) & 0xFF for i in range(n))

def setup(k, sc):
    k.reset()
    tr = k.trace
    cnt = {"io": 0}
    def io_fail():
        i = cnt["io"]; cnt["io"] += 1
        return sc.get("fail") == i
    def lba_of_bx(k):
        bx = k.r("bx")
        return struct.unpack("<I", k.mem(k.KS, bx, 4))[0]
    big = k.has("dsk_rd1p_x")
    def rd1(k, lba):
        f = io_fail(); tr.append(("rd1", lba, f))
        if not f: k.wmem(k.LS, k.off("dsk_secbuf"), pat(lba))
        else: k.wb("dsk_ioerr", sc.get("ioerr", 0x10))
        k.setf(cf=f)
    def wr1(k, lba):
        f = io_fail()
        tr.append(("wr1", lba, hashlib.md5(k.mem(k.LS, k.off("dsk_secbuf"), 512)).hexdigest(), f))
        if f: k.wb("dsk_ioerr", sc.get("ioerr", 0x10))
        k.setf(cf=f)
    if big:
        k.stub("dsk_rd1p_x", lambda k: rd1(k, lba_of_bx(k)))
        k.stub("dsk_wr1p_x", lambda k: wr1(k, lba_of_bx(k)))
    k.stub("dsk_rd1_x", lambda k: rd1(k, k.r("ax")))
    k.stub("dsk_wr1_x", lambda k: wr1(k, k.r("ax")))
    def xfer(k, op):
        hi = k.rw("dsk_lbahi") if k.has("dsk_lbahi") else 0
        lba = k.r("ax") | (hi << 16); n = k.r("cx"); es = k.r("es"); bx = k.r("bx")
        f = io_fail()
        if op == "rd":
            tr.append(("rd", lba, n, es, bx, f))
            if not f:
                for i in range(n): k.wmem(es, bx + i * 512, pat(lba + i))
        else:
            tr.append(("wr", lba, n, es, bx, hashlib.md5(k.mem(es, bx, n * 512)).hexdigest(), f))
        if f: k.wb("dsk_ioerr", sc.get("ioerr", 0x10))
        k.setf(cf=f)
    k.stub("disk_read_x", lambda k: xfer(k, "rd"))
    k.stub("disk_write_x", lambda k: xfer(k, "wr"))
    chain = sc["chain"]          # list of clusters, in order
    lbas = sc["lbas"]            # cluster -> first LBA (32-bit)
    def c2l(k):
        c = k.r("ax")
        if c not in lbas: k.setf(cf=1); tr.append(("c2l-bad", c)); return
        v = lbas[c]; k.w("ax", v & 0xFFFF)
        if k.has("dsk_c2hi"): k.ww("dsk_c2hi", v >> 16)
        k.setf(cf=0)
    k.stub("dsk_clus2lba_x", c2l)
    def nxt(k):
        c = k.r("ax")
        if c in chain and chain.index(c) + 1 < len(chain) and sc.get("nextfail") != c:
            k.w("ax", chain[chain.index(c) + 1]); k.setf(cf=0)
        else:
            tr.append(("next-end", c)); k.setf(cf=1)
    k.stub("dsk_next_clus_x", nxt)
    ai = {"i": 0}
    def alloc(k):
        i = ai["i"]; ai["i"] += 1
        if sc.get("allocfail") == i:
            k.w("ax", sc.get("allocax", 0)); k.setf(cf=1); tr.append(("alloc-fail", i)); return
        k.w("ax", chain[i]); k.setf(cf=0)
        k.w("bx", 0x1111); k.w("cx", 0x2222); k.w("dx", 0x3333); k.w("di", 0x4444)
    k.stub("dskw_alloc", alloc)
    si = {"i": 0}
    def setfat(k):
        i = si["i"]; si["i"] += 1
        f = sc.get("setfatfail") == i
        tr.append(("setfat", k.r("ax"), k.r("dx"), f)); k.setf(cf=f)
    k.stub("dskw_setfat", setfat)
    k.wb("dsk_spc", sc["spc"])
    k.ww("dskw_rem", sc["rem"]); k.ww("dskw_tail", sc["tail"])
    k.ww("dskw_seg", sc["seg"]); k.ww("dskw_src", sc["src"])
    k.wb("dsk_ioerr", 0)
    # the caller's buffer: known bytes, so a read's untouched tail and a
    # write's source are the same on both sides
    random.seed(sc["seed"])
    span = sc["rem"] * 512 + 1024
    k.wmem(sc["seg"], sc["src"], bytes(random.getrandbits(8) for _ in range(span)))
    k.wmem(k.LS, k.off("dsk_secbuf"), bytes(512))

def run_one(k, sc):
    setup(k, sc)
    if sc["op"] == "rd":
        k.ww("dskw_cur", sc["chain"][0] if sc["chain"] else 0)
        k.run("dskw_rdata", bp=0x5555, si=0x6666, dx=0x7777)
    else:
        k.run("dskw_wdata", bp=0x5555, si=0x6666, dx=0x7777)
    span = sc["rem"] * 512 + 1024
    out = dict(trace=list(k.trace), cf=k.cf(), sp=k.r("sp") - k.sp0,
               wseg=k.rw("dskw_wseg"), src=k.rw("dskw_src"), rlen=k.rw("dskw_rlen"),
               buf=hashlib.md5(k.mem(sc["seg"], sc["src"], span)).hexdigest())
    if out["cf"]: out["ax"] = k.r("ax")
    if sc["op"] == "wr" and not out["cf"]:
        out["first"] = k.rw("dskw_first"); out["prev"] = k.rw("dskw_prev")
    return out

def gen(rng):
    spc = rng.choice([1, 1, 2, 4, 8])
    rem = rng.choice([0, 1, 2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 33]) if rng.random() < .8 else rng.randrange(0, 140)
    tail = rng.choice([0, 0, 1, 100, 511]) if rem else 0
    ncl = (rem + spc - 1) // spc
    c = rng.randrange(2, 50); chain = []; lbas = {}
    lba = rng.choice([100, 0xFFF0, 0x1FFF8, 0x10000 - 3, 70000])
    for i in range(ncl + 1):
        chain.append(c); lbas[c] = lba
        if rng.random() < .25:
            c += rng.randrange(2, 9); lba += spc * rng.randrange(2, 9)
        else:
            c += 1; lba += spc
    # the buffer: anywhere, and sometimes right at a DMA page edge
    if rng.random() < .5:
        lin = rng.choice([0x20000, 0x30000, 0x40000]) - rng.choice([0, 1, 15, 16, 0x1F0, 0x200, 0x201, 0x3FF, 0x400, 0x800, 512 * rng.randrange(0, 20) + rng.randrange(0, 512)])
    else:
        lin = 0x20000 + rng.randrange(0, 0x30000)
    src = lin & 15 if rng.random() < .8 else 0
    lin -= (lin & 15) - src if False else 0
    seg = (lin - src) >> 4; 
    sc = dict(op=rng.choice(["rd", "wr"]), spc=spc, rem=rem, tail=tail, chain=chain, lbas=lbas,
              seg=seg, src=src, seed=rng.randrange(1 << 30))
    r = rng.random()
    if r < .25: sc["fail"] = rng.randrange(0, 6); sc["ioerr"] = rng.choice([0x10, 0x03, 0x80])
    elif r < .30 and chain: del sc["lbas"][rng.choice(chain)]
    elif r < .35 and chain: sc["nextfail"] = rng.choice(chain)
    elif r < .40: sc["allocfail"] = rng.randrange(0, 4); sc["allocax"] = rng.choice([0, 0xFFFF])
    elif r < .45: sc["setfatfail"] = rng.randrange(0, 4)
    return sc

def main(kern, n, tip="t1", seed=7, poke=None):
    b, t = pair(kern, tip)
    rng = random.Random(seed); bad = 0; stg = 0; tails = 0; errs = 0
    for i in range(n):
        sc = gen(rng)
        o0 = run_one(b, sc)
        if poke: t.reset()
        setup(t, sc)
        o1 = run_one_p(t, sc, poke) if poke else run_one(t, sc)
        stg += sum(1 for e in o0["trace"] if e[0] in ("rd1", "wr1")); errs += o0["cf"]
        if o0 != o1:
            bad += 1
            if bad <= 3:
                print("DIFF", sc); print(" base", o0); print(" tip ", o1)
    print("%s walk: %d scenarios, %d staged sectors, %d failures among them, %d DIFFERENCES" % (kern, n, stg, errs, bad))
    return bad

def run_one_p(k, sc, poke):
    # the same as run_one, with a planted break written after setup's reset
    setup(k, sc)
    name, o, data = poke
    k.uc.mem_write(k.lin(name) + o, bytes(data))
    if sc["op"] == "rd":
        k.ww("dskw_cur", sc["chain"][0] if sc["chain"] else 0)
        k.run("dskw_rdata", bp=0x5555, si=0x6666, dx=0x7777)
    else:
        k.run("dskw_wdata", bp=0x5555, si=0x6666, dx=0x7777)
    span = sc["rem"] * 512 + 1024
    out = dict(trace=list(k.trace), cf=k.cf(), sp=k.r("sp") - k.sp0,
               wseg=k.rw("dskw_wseg"), src=k.rw("dskw_src"), rlen=k.rw("dskw_rlen"),
               buf=hashlib.md5(k.mem(sc["seg"], sc["src"], span)).hexdigest())
    if out["cf"]: out["ax"] = k.r("ax")
    if sc["op"] == "wr" and not out["cf"]:
        out["first"] = k.rw("dskw_first"); out["prev"] = k.rw("dskw_prev")
    return out

if __name__ == "__main__":
    kern = sys.argv[1]; n = int(sys.argv[2])
    tip = sys.argv[3] if len(sys.argv) > 3 else "t1"
    sys.exit(1 if main(kern, n, tip) else 0)
