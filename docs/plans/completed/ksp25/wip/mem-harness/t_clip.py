"""clip_put / clip_get / clip_size: base against tip, random sequences."""
import sys, random, struct
from kh import K
arm = sys.argv[1] if len(sys.argv) > 1 else "big"
seed = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 1
BREAK = "--break" in sys.argv
A = K("/home/user/ksp25/scratch/mem/base-" + arm)
B = K("/home/user/ksp25/scratch/mem/tip-" + arm)
random.seed(seed)
SRC = 0x9800; DST = 0xA800
MC = A.equ["MC_SIZE"]; MM = A.equ["MEM_MAX"]

def heap(k):
    t = k.rb(k.lin("mem_tab"), MC*MM)
    recs = []
    for i in range(MM):
        seg, para, own, dma, rl = struct.unpack_from("<5H", t, i*MC)
        if seg: recs.append((seg, para, own, dma, bool(rl)))
    return tuple(recs)

def clipstate(k):
    seg = k.gw("clip_seg"); nb = k.gw("clip_bytes"); kb = k.gb("clip_kb")
    data = k.rb(seg*16, nb) if seg else b""
    return (seg, nb, kb, data, heap(k))

tot = 0
for trial in range(40):
    top = random.choice([0x9000, 0x2400, 0x2200, 0x2040])    # roomy ... a heap that refuses
    for k in (A, B):
        k.reset(); k.sw("mem_base", 0x2000); k.sw("mem_top", top)
        if BREAK and k is B:          # clip_get answers the wrong count
            a0 = k.lin("clip_get"); code = k.rb(a0, 40); i = code.index(b"\x89\xF1")   # mov cx, si
            k.uc.mem_write(a0 + i, b"\x89\xF9")                                        # mov cx, di
    for step in range(20):
        op = random.choice(["put", "put", "get", "get", "size", "put0"])
        ln = random.choice([1, 2, 500, 1024, 1025, 2048, 3000, 5000, 32768, 32769, 40000, random.randrange(1, 33000)])
        cap = random.choice([0, 1, 10, 1024, 4000, 40000, random.randrange(0, 40000)])
        text = bytes(random.getrandbits(8) for _ in range(min(ln, 33000)))
        regs = {r: random.getrandbits(16) for r in ("ax", "bx", "dx", "bp")}
        fl = random.choice([0x0202, 0x0203, 0x0246])
        res = []
        for k in (A, B):
            k.uc.mem_write(SRC*16 + 0x10, text)
            k.uc.mem_write(DST*16, b"\xEE" * 0xA000)
            if op in ("put", "put0"):
                cx = 0 if op == "put0" else ln
                r = k.call("clip_put", es=SRC, si=0x10, cx=cx, di=0x1111, flags=fl, limit=3_000_000, **regs)
                lost = [x for x in ("ax", "bx", "dx", "bp") if r[x] != regs[x]]
                if r["cx"] != cx or r["si"] != 0x10 or r["di"] != 0x1111 or r["es"] != SRC or r["ds"] != k.kseg: lost.append("cx/si/di/es/ds")
                res.append((r["ok"], r["spd"], r["cf"], tuple(lost), clipstate(k)))
            elif op == "get":
                r = k.call("clip_get", es=DST, di=0x20, cx=cap, si=0x2222, flags=fl, limit=3_000_000, **regs)
                lost = [x for x in ("bx", "dx", "bp") if r[x] != regs[x]]
                if r["si"] != 0x2222 or r["di"] != 0x20 or r["es"] != DST or r["ds"] != k.kseg: lost.append("si/di/es/ds")
                res.append((r["ok"], r["spd"], r["cf"], tuple(lost), r["ax"], r["cx"], k.rb(DST*16, 0xA000), clipstate(k)))
            else:
                r = k.call("clip_size", flags=fl, **regs)
                res.append((r["ok"], r["spd"], r["cf"], (), r["ax"], clipstate(k)))
        tot += 1
        if res[0] != res[1] or not res[0][0] or res[1][3]:
            print("MISMATCH trial", trial, "step", step, op, ln, cap)
            for x, y in zip(res[0], res[1]):
                if x != y: print("  base", repr(x)[:200], "\n  tip ", repr(y)[:200])
            if res[1][3]: print("  tip lost", res[1][3])
            sys.exit(1)
print("clip: %d ops identical on kern_%s" % (tot, arm))
