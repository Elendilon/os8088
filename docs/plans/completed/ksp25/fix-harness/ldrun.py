#!/usr/bin/env python3
import sys, os, hashlib, struct
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ldr import Mach
BASE = os.environ.get("KSP25_BASE", "/home/user/ksp25/base/tree")      # a built tree of f04724c0a
def one(tree, img, sub, **kw):
    m = Mach(tree, img, sub, **kw)
    ok = m.boot()
    reads = [x for x in m.log13 if x[0] == "read"]
    res = dict(ok=ok, err=getattr(m, "err", ""), n13=len(reads), nreset=sum(1 for x in m.log13 if x[0] == "reset"),
               errs=[x for x in m.log13 if x[0].startswith("ERR")],
               reads=[(x[1], x[2]) for x in reads], tty=m.tty, log10=m.log10)
    if ok:
        # the kernel image: what the loader left at KERNEL_SEG against the build's own kernel.bin
        kb = open(os.path.join(m.bd, "kernel.bin"), "rb").read()[m.equ["BOOT2_PAD"]:]
        mem = m.rd(m.KSEG, 0, len(kb))
        diff = [i for i in range(len(kb)) if kb[i] != mem[i]]
        res["imgdiff"] = len(diff)
        res["diffsyms"] = sorted(set(near(m, i) for i in diff))
        kind, fb = m.fb()
        res["kind"] = kind; res["fb"] = hashlib.md5(fb).hexdigest()[:12]; res["fbset"] = sum(bin(b).count("1") for b in fb)
        res["dl"] = m.r("dx") & 0xFF
        res["live"] = m.kvar("spl_live"); res["busy"] = m.kvar("spl_busy")
        res["cylrun"] = struct.unpack("<H", m.rd(m.KSEG, 4, 2))[0]; res["t0"] = struct.unpack("<H", m.rd(m.KSEG, 0xC, 2))[0]
        res["fseg"] = m.kvar("spl_fseg", 2); res["vec08"] = m.rd(0, 0x20, 4).hex()
        res["outs"] = hashlib.md5(repr(m.outs).encode()).hexdigest()[:10]; res["nouts"] = len(m.outs)
    return m, res
_tab = {}
def near(m, off):
    key = id(m)
    if key not in _tab:
        t = sorted((v, n) for n, (s, v) in m.sym.items() if s in (".text", ".bss") and "." not in n)
        _tab[key] = t
    t = _tab[key]
    import bisect
    i = bisect.bisect_right(t, (off, "~")) - 1
    return "%s+%d" % (t[i][1], off - t[i][0]) if i >= 0 else hex(off)
if __name__ == "__main__":
    img = sys.argv[1]; sub = sys.argv[2] if len(sys.argv) > 2 else ""
    kw = {}
    for a in sys.argv[3:]:
        k, v = a.split("="); kw[k] = int(v) if v.isdigit() else v
    for tree in (BASE, "."):
        m, r = one(tree, img, sub, **kw)
        print("==", tree)
        for k, v in r.items():
            s = repr(v)
            print("  %-9s %s" % (k, s if len(s) < 400 else s[:400] + "..."))
