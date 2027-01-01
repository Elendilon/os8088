#!/usr/bin/env python3
"""spl2.py - drive the loading screen's kernel-side entries after the loader (K1) or as a hard-disk boot would (K2),
and compare base against the working tree step by step.
    spl2.py <img> <sub> [adapter=..] [memkb=..] [mode=k1|k2] [cpu8088=0|1] [bios=..]"""
import sys, os, hashlib, struct
sys.path.insert(0, "/home/user/ksp25/scratch/boot")
from ldr import Mach, R
BASE = "/home/user/ksp25/base/tree"

ARMOF = {"": "big", "smallk": "small", "emuk": "emu", "megak": "mega"}
def near(m, name, regs, far=False):
    """call a blob routine NEAR (stage 2's way), DS = CS = the blob, on the boot stack"""
    sec, v = m.sym[name]
    for k, val in regs.items(): m.s(k, val)
    ss, sp = m.r("ss"), (m.r("sp") - 2) & 0xFFFF
    m.u.mem_write(ss * 16 + sp, struct.pack("<H", 0xFFF0)); m.s("sp", sp)
    m.w(m.BLOB, 0xFFF0, b"\xF4")
    ok = m.run(m.BLOB, v, m.BLOB * 16 + 0xFFF0)
    return "ok" if ok else "FAIL " + getattr(m, "err", "")
def irq0(m):
    """IRQ0 through the IVT, whoever holds it"""
    off, seg = struct.unpack("<HH", m.rd(0, 0x20, 4))
    saved = {k: m.r(k) for k in ("ax", "bx", "cx", "dx", "si", "di", "bp", "ds", "es", "fl")}
    ss, sp = m.r("ss"), (m.r("sp") - 6) & 0xFFFF
    m.u.mem_write(ss * 16 + sp, struct.pack("<HHH", 0xFFF0, 0xF000, 0x0293))
    m.s("sp", sp); m.w(0xF000, 0xFFF0, b"\xF4")
    ok = m.run(seg, off, 0xF0000 + 0xFFF0)
    now = {k: m.r(k) for k in saved}
    return ("ok" if ok else "FAIL " + getattr(m, "err", "")) + ("" if all(now[k] == saved[k] for k in saved if k != "fl") else " REGS-CHANGED")
def setup(tree, img, sub, mode, **kw):
    if mode in ("t", "k2"):
        arm = ARMOF[sub]
        if tree == BASE:
            kw2 = dict(binpath=os.path.join(BASE, "build", sub, "kernel-full.bin"), mappath=os.path.join(BASE, "build", sub, "kernel.map"))
        else:
            kw2 = dict(binpath="/home/user/ksp25/scratch/boot/%s.bin" % arm, mappath="/home/user/ksp25/scratch/boot/%s.map" % arm)
        m = Mach(tree, None, sub, **kw, **kw2)
        kb = open(m.binpath, "rb").read()
        pad = m.equ["BOOT2_PAD"]
        m.w(m.KSEG, 0, kb[pad:m.equ["MODC_START"]]); m.w(m.BLOB, 0, kb[:pad])
        m.u.mem_write(0x46C, struct.pack("<H", 0x1234))
        m.u.mem_write(0x20, struct.pack("<HH", 0xFFE0, 0xF000)); m.w(0xF000, 0xFFE0, b"\xCF")
        m.pre = []
        if mode == "t":
            # stage 2's ticks, on the boot sector's stack, then the handover's unhook and spl_fseg
            m.s("ss", 0x9F00); m.s("sp", 0x7C00)
            T = 157
            for i, done in enumerate((0, 11, 29, 47, 65, 83, 101, 119, 137, 155, 157)):
                r = near(m, "spl_tick", dict(ax=done, dx=T, ds=m.BLOB, es=0x1234, bx=1, cx=2, si=3, di=4, bp=5))
                m.pre.append(("tick%d" % i, r + (" DS!" if m.r("ds") != m.BLOB else ""), state(m)))
                tick(m, 3)
                r = irq0(m); m.pre.append(("irq%d" % i, r, state(m)))
                tick(m, 4)
                r = irq0(m); m.pre.append(("irq%db" % i, r, state(m)))
            r = near(m, "spl_unhook", dict(ds=m.BLOB, es=m.KSEG))
            m.pre.append(("unhook", r + (" DS!" if m.r("ds") != m.BLOB else ""), state(m)))
        sec, v = m.sym["spl_fseg"]; m.w(m.KSEG, v, struct.pack("<H", m.BLOB))
    else:
      m = Mach(tree, img, sub, **kw)
      m.pre = []
      if mode == "k1":
        assert m.boot(), "loader did not hand off: %s %s" % (getattr(m, "err", ""), m.tty)
    # the kernel's side: a stack, its segments, font_run_x stubbed and logged
    m.s("ss", m.equ["LOW_SEG"]); m.s("sp", m.equ["STK0_TOP"]); m.s("ds", m.KSEG); m.s("es", m.KSEG)
    fr = m.sym["font_run_x"][1]
    m.w(m.KSEG, fr, b"\xC3")
    from unicorn import UC_HOOK_CODE
    def logfr(u, addr, size, ud):
        es, si = m.r("es"), m.r("si")
        s = m.rd(es, si, 40).split(b"\0")[0]
        m.frun.append((m.r("ax"), m.r("cx"), m.r("dx"), s))
    a = m.KSEG * 16 + fr
    m.u.hook_add(UC_HOOK_CODE, logfr, None, a, a)
    # an IRET for the chained int 08h
    m.w(0xF000, 0xFFE0, b"\xCF")
    return m

def state(m):
    kind, fb = m.fb()
    d = dict(fb=hashlib.md5(fb).hexdigest()[:10], kind=kind, nfr=len(m.frun), nout=len(m.outs),
             outs=hashlib.md5(repr(m.outs).encode()).hexdigest()[:8],
             live=m.kvar("spl_live"), busy=m.kvar("spl_busy"), quiet=m.kvar("spl_quiet"),
             done=m.kvar("spl_done", 2), total=m.kvar("spl_total", 2), on=m.kvar("spl_on"),
             modes=tuple(x for x in m.log10), vec08=m.rd(0, 0x20, 4).hex())
    d["regs"] = tuple(m.r(k) for k in ("ax", "bx", "cx", "dx", "si", "di", "bp", "ds", "es", "sp")) + (m.r("fl") & 0x8D5,)
    return d

def tick(m, n=1):
    t = struct.unpack("<H", m.u.mem_read(0x46C, 2))[0]
    m.u.mem_write(0x46C, struct.pack("<H", (t + n) & 0xFFFF))

def blobcall(m, name, regs=None):
    if name not in m.sym: return "absent"
    sec, v = m.sym[name]
    seg = m.BLOB if sec == ".boot2" else m.KSEG
    base = dict(ax=0x1111, bx=0x2222, cx=0x3333, dx=0x4444, si=0x5555, di=0x6666, bp=0x7777, ds=m.KSEG, es=m.KSEG, fl=0x0A93)
    base.update(regs or {})
    ok = m.farcall(seg, v, base)
    return "ok" if ok else "FAIL " + getattr(m, "err", "")

def isr(m):
    """one IRQ0 as the BIOS's vector would deliver it to spl_isr, its chain pointed at an IRET"""
    sec, v = m.sym["spl_isr"]
    o8 = m.sym["spl_old08"][1]
    m.w(m.BLOB, o8, struct.pack("<HH", 0xFFE0, 0xF000))
    u = m.u
    for k, val in dict(ax=0x1111, bx=0x2222, cx=0x3333, dx=0x4444, si=0x5555, di=0x6666, bp=0x7777, ds=0x4321, es=0x8765, fl=0x0A93).items(): m.s(k, val)
    ss, sp = m.r("ss"), (m.r("sp") - 6) & 0xFFFF
    u.mem_write(ss * 16 + sp, struct.pack("<HHH", 0xFFF0, 0xF000, 0x0293))
    m.s("sp", sp); m.w(0xF000, 0xFFF0, b"\xF4")
    ok = m.run(m.BLOB, v, 0xF0000 + 0xFFF0)
    return "ok" if ok else "FAIL " + getattr(m, "err", "")

def script(m, mode):
    out = list(m.pre)
    def step(label, res):
        out.append((label, res, state(m)))
    if mode == "k2":
        step("vid_init", blobcall(m, "vid_init"))
    for i in range(3):
        tick(m, 2); step("step%d" % i, blobcall(m, "splf_step"))
    if mode in ("k1", "t"):
        step("vid_init", blobcall(m, "vid_init"))
    step("msg_mouse", blobcall(m, "ovl_spl_msg_mouse"))
    for i in range(2):
        tick(m, 5); step("stepq%d" % i, blobcall(m, "spl_stepq"))
    tick(m, 4); step("anim", blobcall(m, "splf_anim"))
    tick(m, 4); step("isr", isr(m))
    # the ISR refused while quiet / busy
    for nm in ("spl_quiet", "spl_busy"):
        sec, v = m.sym[nm]; m.w(m.KSEG, v, b"\x01"); tick(m, 4); step("isr-" + nm, isr(m)); m.w(m.KSEG, v, b"\x00")
    step("msg_fdd", blobcall(m, "ovl_spl_msg_fdd"))
    step("msg_cfg", blobcall(m, "ovl_spl_msg_cfg"))
    if "bdt_base" in m.sym:
        step("msg_drv", blobcall(m, "ovl_spl_msg_drv", dict(ax=0x0502, si=m.sym["bdt_hdd"][1])))
        step("msg_drv2", blobcall(m, "ovl_spl_msg_drv", dict(ax=0x630C, si=m.sym["bdt_sound"][1])))
    # the boot's adapter switch: the kind changed under a live splash, then spl_reset
    if "spl_reset" in m.sym and "bvs_apply" in m.sym:
        kind = m.kvar("vid_kind")
        new = 2 if kind != 2 else 1           # to CGA, or from it to Hercules
        sec, v = m.sym["vid_kind"]; m.w(m.KSEG, v, bytes([new]))
        step("apply", blobcall(m, "bvs_apply"))
        sec, v = m.sym["spw_near"]
        step("setmode", "ok" if m.farcall(m.KSEG, v, dict(bp=m.sym["vid_setmode"][1], ds=m.KSEG, es=m.KSEG)) else "FAIL")
        tick(m, 3); step("reset", blobcall(m, "spl_reset"))
        tick(m, 2); step("step-after-reset", blobcall(m, "splf_step"))
    for i in range(30):
        tick(m, 1); r = blobcall(m, "splf_step")
    step("steps30", r)
    step("msg_boot", blobcall(m, "ovl_spl_msg_boot"))
    tick(m, 3); step("finish", blobcall(m, "spl_finish"))
    tick(m, 3); step("step-after-finish", blobcall(m, "splf_step"))
    step("msg-after-finish", blobcall(m, "ovl_spl_msg_mouse"))
    step("finish2", blobcall(m, "spl_finish"))
    tick(m, 4); step("isr-after", isr(m))
    return out, m

if __name__ == "__main__":
    img = sys.argv[1]; sub = sys.argv[2]
    kw = {}; mode = "k1"; verbose = False
    for a in sys.argv[3:]:
        k, v = a.split("=")
        if k == "mode": mode = v
        elif k == "v": verbose = True
        else: kw[k] = int(v) if v.isdigit() else v
    res = []
    for tree in (BASE, "."):
        m = setup(tree, img, sub, mode, **kw)
        res.append(script(m, mode))
    (a, ma), (b, mb) = res
    bad = 0
    for (la, ra, sa), (lb, rb, sb) in zip(a, b):
        d = [k for k in sa if sa[k] != sb[k] and not (k == "regs" and (la.startswith(("tick", "irq", "unhook", "vid_init", "apply", "setmode"))))]
        flag = "" if (ra == rb and not d) else "  <<< DIFF " + ",".join(d)
        if flag: bad += 1
        if verbose or flag:
            print("%-18s %-7s %-7s fb=%s/%s nfr=%d live=%d done=%d/%d%s" % (la, ra, rb, sa["fb"], sb["fb"], sa["nfr"], sa["live"], sa["done"], sa["total"], flag))
            if "regs" in d: print("     regs base", ["%04X" % x for x in sa["regs"]], "\n     regs new ", ["%04X" % x for x in sb["regs"]])
    fra, frb = ma.frun, mb.frun
    print("font_run_x calls: base %d new %d same=%s; last=%r" % (len(fra), len(frb), fra == frb, fra[-1] if fra else None))
    print("spl2 %s %s %s: %d steps, %d differ" % (img, mode, kw, len(a), bad))
