"""mega_svc (mega-b's batch 2): kern_mega's BIOS reflection, base against new.
    python3 t_megasvc.py [cases] [seed] [--break NAME] [--cost]
The kernel's own bytes run in REAL PROTECTED MODE under unicorn: a GDT (and an
LDT over it) as mega_enter builds one, a caller on LOW_SEG's stack, on a stack
of its own with and without one lent, or on the lent one; then down by CR0 (a
386) or by the RESET (a 286: the null IDT's `int 3` is answered by throwing
every register away and starting at 40:67 in real mode, with the 8259
re-initialised behind its back or not); the BIOS, which is this script: it
logs what it was entered with (every register, IF, SS:SP, the IVT's hooked
cells, the masks) and answers with other registers, flags, ES and DS, ticks
and caught IRQs; and back. Compared: the log (every OUT in order, every
routine called out to), the registers, FLAGS and stack the caller gets, and
the kernel's words by name. Two differences are the point and are left out:
the order the two IMRs are READ in, and the bytes under the caller's SP."""
import os, random, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kh
from dh import *
from unicorn import UC_HOOK_INSN
from unicorn.x86_const import UC_X86_INS_IN, UC_X86_INS_OUT, UC_X86_REG_CR0, UC_X86_REG_IDTR, UC_X86_REG_GDTR
argv = sys.argv[1:]
brk = argv.pop(argv.index("--break") + 1) if "--break" in argv else None
a = [x for x in argv if not x.startswith("--")]
N = int(a[0]) if a else 2000; seed = int(a[1]) if len(a) > 1 else 1
H = os.environ.get("KSP25_H", "/tmp/h")
MEGAPARA = 0x8000                       # where `.mega` is put (linear 80000h)
kh.SEG_OF[".mega"] = "MEGA_AT"
_p = kh.K._parse
def _parse(self, path):
    _p(self, path); self.equ["MEGA_AT"] = MEGAPARA
kh.K._parse = _parse
GDT, IDT, MXT, TR = 0x90000, 0xA8000, 0xAA000, 0x5000
HIGH = 0x3000 | 4                       # an LDT selector whose base is above 1MB
FOREIGN, LENT, LENTPAR = 0x6000, 0x6808, 0x6900

class M(DK):
    def __init__(self, prefix):
        super().__init__(prefix); k = self; self.meter = False; self.price = clocks286
        q = self.equ
        def desc(sel, base, code=0, limit=0xFFFF):
            k.uc.mem_write(GDT + (sel & 0xFFF8), struct.pack("<HHBBH", limit, base & 0xFFFF, base >> 16 & 255, 0x9A if code else 0x92, (base >> 24) << 8))
        for i in range(8, 0xA000, 8): desc(i, i * 16)
        desc(0, 0); desc(q["KERNEL_SEG"], k.kseg * 16, 1); desc(q["COLD_SEG"], k.cseg * 16, 1)
        for n, b in (("LOW0", 0), ("KDATA", k.kseg * 16), ("WIN", GDT), ("LDTD", GDT), ("IDT", IDT), ("MXT", MXT), ("PSCR", 0xB0000)): desc(q["MEGA_SEL_" + n], b)
        desc(q["MEGA_SEL_CODE"], MEGAPARA * 16, 1)
        k.uc.mem_write(GDT + q["MEGA_SEL_LDT"], struct.pack("<HHBBH", 0xFFFF, GDT & 0xFFFF, GDT >> 16, 0x82, 0))
        desc(TR, TR * 16, 1); desc(LENT, LENTPAR * 16); desc(HIGH, 0x200000)
        k.uc.mem_write(k.lin("mega_gdtr"), struct.pack("<HI", 0xFFFF, GDT))
        k.uc.mem_write(k.lin("mega_idtr"), struct.pack("<HI", 0x3FF, IDT))
        k.uc.mem_write(k.lin("mega_hibnc"), b"\xCB"); k.uc.ctl_remove_cache(k.lin("mega_hibnc"), k.lin("mega_hibnc") + 1)
        uc = k.uc
        for h, n in ((self.h_fd13, "mega_fd13"), (self.h_far, "mega_hibnc"), (self.h_fault, "mega_fault"),
                     (self.h_judge, "mega_fdjudge"), (self.h_hook, "sch_rhook"), (self.h_m33, "mega_m33go")):
            uc.hook_add(UC_HOOK_CODE, h, n, k.lin(n), k.lin(n))
        uc.hook_add(UC_HOOK_INSN, self.h_in, None, 1, 0, UC_X86_INS_IN)
        uc.hook_add(UC_HOOK_INSN, self.h_out, None, 1, 0, UC_X86_INS_OUT)
    def _intr(self, uc, no, ud):
        pm = uc.reg_read(UC_X86_REG_CR0) & 1
        if pm:
            if no == 3: self.drop = self.g("ip") - 2 == self.off("mega_svc_lo.rdown"); uc.emu_stop(); self.stop = "reset"; return
            self.log.append(("PMINT", no)); return
        self.bios(no)
    def g(self, r): return self.uc.reg_read(kh.REG[r])
    def s(self, **kw):
        for r, v in kw.items(): self.uc.reg_write(kh.REG[r], v & 0xFFFF)
    def sbase(self):
        ss = self.g("ss"); return LENTPAR * 16 if ss == LENT and self.uc.reg_read(UC_X86_REG_CR0) & 1 else ss * 16
    def ret(self):
        sp = self.g("sp"); self.s(ip=self.rw(self.sbase() + sp), sp=sp + 2)
    def trash(self, rs):
        self.s(**{x: self.r.randrange(65536) for x in rs})
    def h_fd13(self, uc, a_, sz, n):
        self.log.append((n, [self.g(x) for x in ("bp", "ds")][1], self.rb(self.sbase() + self.g("bp"), 26).hex()))
        self.trash(("ax", "bx", "cx", "dx", "si", "di")); c = self.r.random() < .8
        uc.reg_write(kh.REG["fl"], self.g("fl") & ~1 | c); self.ret()
    def h_far(self, uc, a_, sz, n): self.log.append((n, self.rb(self.sbase() + self.g("bp"), 26).hex())); self.trash(("ax", "bx", "cx", "dx", "si", "di"))
    def h_fault(self, uc, a_, sz, n):
        sp = self.g("sp"); self.log.append((n, self.rb(self.sbase() + sp, 10).hex(), [self.g(x) for x in ("ax", "bx", "cx", "dx", "si", "di", "bp", "ds", "es")])); uc.emu_stop(); self.stop = "fault"
    def h_judge(self, uc, a_, sz, n): self.log.append((n, self.g("ds"), self.rb(self.sbase() + self.g("bp"), 30).hex())); self.ret()
    def h_hook(self, uc, a_, sz, n):
        self.log.append((n, self.g("ds"), self.gw("sch_rpend"))); self.trash(("ax", "bx", "cx", "dx", "si", "di", "bp")); self.ret()
    def h_m33(self, uc, a_, sz, n): self.log.append((n,)); self.ret()
    def h_in(self, uc, port, size, ud):
        if port == 0x21: return self.imr[0]
        if port == 0xA1: return self.imr[1]
        if port == 0x64: return 0
        if port == 0x3F4: return 0xD0 if self.res else 0x80 if self.fdc else 0
        if port == 0x3F5: return self.res.pop(0) if self.res else 0
        self.log.append(("in", port)); return 0
    def h_out(self, uc, port, size, val, ud):
        self.log.append(("out", port, val & 0xFF))
        if port == 0x21: self.imr[0] = val & 255
        if port == 0xA1: self.imr[1] = val & 255
        if port == 0x3F5 and val & 255 == 8:        # SENSE INTERRUPT: a 765 reset owes four answers
            self.res = [0xC0 | self.nsen, 0] if self.nsen < 4 and self.fdc == 2 else [0x80]; self.nsen += 1
        if port == 0x70: self.cmi = val & 0x7F
        if port == 0x71: self.cmos[self.cmi] = val & 255
    def cells(self):
        """the IVT's hooked vectors, a stub as its line and not its address"""
        o = []; c2 = self.off("mega_cap2")
        for v in list(range(0x0A, 0x10)) + list(range(0x22, 0x28)) + [0x33]:
            of, sg = self.rw(v * 4), self.rw(v * 4 + 2)
            o.append(("stub", of - c2) if sg == self.kseg and c2 <= of < c2 + 30 else "cap33" if sg == self.kseg and of == self.off("mega_cap33") else (of, sg))
        return o
    def bios(self, no):
        r = self.r; uc = self.uc; sp = self.g("sp")
        self.log.append(("BIOS", no, [self.g(x) for x in ("ax", "bx", "cx", "dx", "si", "di", "bp", "ds", "es")], self.g("fl") & 0x200, sp, self.g("ss") - (self.lseg if self.g("ss") == self.lseg else 0),
                         self.rb(self.g("ss") * 16 + sp, 8).hex() if self.g("ss") != self.lseg else "", self.cells(), list(self.imr), self.gw("k_dsel"), self.cmos.get(15), self.gb("mega_capsw")))
        self.trash(("ax", "bx", "cx", "dx", "si", "di", "bp")); uc.reg_write(kh.REG["fl"], r.randrange(65536) & 0xCD5 | 2)
        x = r.random()
        if x < .3: self.s(es=r.choice((0, 0x40, 0xF000, 0x6000, 0x60, 0x30, 0xFFFF)))
        if x < .1: self.s(ds=r.choice((0, 0x40, 0xF000, 0x6010)))
        t = r.choice((0, 0, 1, 2, 7, 40)); v = (self.rw(0x46C) | self.rw(0x46E) << 16) + t
        self.ww(0x46C, v); self.ww(0x46E, v >> 16)
        if r.random() < .3: self.sb("mega_irqpend", r.choice((4, 8, 0x10, 0x20, 0x80, 0xBC)))
        if r.random() < .1: self.sb("mega_m33n", 1)

    def go(self, c, r):
        """one reflection: c the case's numbers (the same for both kernels)"""
        uc = self.uc; self.r = random.Random(r); self.log = []; self.stop = None; self.imr = list(c["imr"]); self.cmos = {}; self.cmi = 0; self.fdc = c["fdc"]; self.res = []; self.nsen = 0
        for n, v in c["b"].items(): self.sb(n, v)
        for n, v in c["w"].items(): self.sw(n, v)
        for v, (o, s) in c["ivt"].items():
            self.ww(v * 4, o); self.ww(v * 4 + 2, self.kseg if s == "K" else s)
        self.ww(0x46C, c["tick"] & 0xFFFF); self.ww(0x46E, c["tick"] >> 16)
        self.sb("mega_on", 1); self.sb("mega_pm", 1) if self.has("mega_pm") else None
        self.sw("k_dsel", self.equ["MEGA_SEL_KDATA"]); self.sb("cpu_tier", c["tier"]); self.sb("mega_drop", 0)
        self.sw("vid_seg", 0xB800 // 2 // 8 * 8); self.sw("k_vsa", 0x5800); self.sw("mega_vsw", 0); self.sw("mega_vsw", 0, 4)
        ss = self.lseg if c["stack"] == "low" else LENT if c["stack"] == "onlent" else FOREIGN
        self.sw("mega_rsseg", LENT if c["stack"] in ("lent", "onlent") else 0); self.sw("mega_rstop", 0x400); self.sw("mega_rspar", LENTPAR)
        sp0 = self.off("sch_stacks") + 0x600 if ss == self.lseg else 0x380; self.top = sp0
        self.uc.mem_write(self.sb_of(ss) + sp0, c["above"])
        g = c["regs"]; w = lambda v: struct.pack("<H", v & 0xFFFF)
        code = b"\xFA\x2E\x0F\x01\x16" + w(0xF00) + b"\x2E\x0F\x01\x1E" + w(0xF08) + b"\x0F\x01\xE0\x0C\x01\x0F\x01\xF0\xEA"
        code += w(len(code) + 4) + w(TR)
        code += b"\xB8" + w(self.equ["MEGA_SEL_LDT"]) + b"\x0F\x00\xD0" + b"\xB8" + w(ss) + b"\x8E\xD0\xBC" + w(sp0)
        tail = b"".join(bytes([0xB8 + i]) + w(g[x]) for i, x in ((3, "bx"), (1, "cx"), (2, "dx"), (6, "si"), (7, "di"), (5, "bp")))
        tail += b"\xB8" + w(g["ds"]) + b"\x8E\xD8\xB8" + w(g["es"]) + b"\x8E\xC0\xB8" + w(g["ax"]) + b"\xEA" + w(self.off("mega_svc")) + w(self.equ["MEGA_SEL_CODE"])
        pre = lambda ip: b"\x68" + w(c["fl"]) + b"\x0E\x68" + w(ip) + b"\x68" + w(c["vec"])
        ip = len(code) + len(pre(0)) + len(tail); code += pre(ip) + tail + b"\xF4"; self.iret_ip = ip
        uc.mem_write(TR * 16, code); uc.mem_write(TR * 16 + 0xF00, struct.pack("<HI", 0xFFFF, GDT)); uc.mem_write(TR * 16 + 0xF08, struct.pack("<HI", 0x3FF, IDT))
        uc.ctl_remove_cache(TR * 16, TR * 16 + 0x200)
        uc.reg_write(UC_X86_REG_CR0, 0x10); uc.reg_write(UC_X86_REG_IDTR, (0, 0, 0x3FF, 0)); self.s(cs=TR, ip=0, ss=0x40, sp=0x100)
        uc.reg_write(kh.REG["fl"], 2)
        # the patched bytes as the kernel's last reflection left them
        uc.mem_write(self.lin("mega_svc_lo.intop") + 1, b"\x10"); uc.ctl_remove_cache(self.lin("mega_svc_lo"), self.lin("mega_svc_lo") + 256)
        self.meter_on(); n = 0
        uc.emu_start(TR * 16, 0, count=200000)
        while self.stop == "reset" and n < 3:
            n += 1; self.stop = None
            self.log.append(("RESET", self.drop, self.cmos.get(15), self.rw(0x469), self.rw(0x467) - self.off("mega_r286" if self.has("mega_r286") else "mega_svc_lo.r286l")))
            to = self.rw(0x467), self.rw(0x469)
            uc.reg_write(UC_X86_REG_CR0, 0x10); uc.reg_write(UC_X86_REG_IDTR, (0, 0, 0x3FF, 0)); uc.reg_write(UC_X86_REG_GDTR, (0, 0, 0, 0))
            self.trash(("ax", "bx", "cx", "dx", "si", "di", "bp")); self.s(cs=to[1], ip=to[0], ss=0x30, sp=0x100, ds=self.r.choice((0, 0xF000, 0x40)), es=self.r.choice((0, 0xF000)))
            uc.reg_write(kh.REG["fl"], 2 | self.r.randrange(256) & 0xD5)
            if c["reinit"]: self.imr = [0x00, 0x00] if c["reinit"] == 1 else [0xFF, 0xFF]
            uc.emu_start(to[1] * 16 + to[0], 0, count=200000)
        self.meter_off()
        o = {x: self.g(x) for x in ("ax", "bx", "cx", "dx", "si", "di", "bp", "ds", "es")}
        o["ss"] = self.g("ss") - (self.lseg if ss == self.lseg else 0); o["sp"] = self.g("sp") - sp0; o["fl"] = self.g("fl") & 0xFD5
        o["ip"] = self.g("ip") - ip if not self.stop else None; o["pe"] = uc.reg_read(UC_X86_REG_CR0) & 1; o["stop"] = self.stop
        for x in ("ds", "es"):
            if o[x] == self.lseg: o[x] = "LOW"
        o["mem"] = {x: self.gw(x) for x in WORDS}; o["memb"] = {x: self.gb(x) for x in BYTES}
        if o["mem"]["mega_pss"] == self.lseg: o["mem"]["mega_pss"] = "LOW"
        o["bda"] = (self.rw(0x46C), self.rw(0x46E), self.rw(0x43E)); o["ivt"] = self.cells(); o["imr"] = self.imr; o["above"] = self.rb(self.sb_of(ss) + sp0, 32).hex()
        fb = struct.pack("<H", self.off("mega_svc_fb")).hex() + struct.pack("<H", self.equ["MEGA_SEL_CODE"]).hex()
        nz = lambda z: z.replace(fb, "<svc_fb>") if isinstance(z, str) else z       # (the lent frame's return: an address)
        return [tuple(nz(z) for z in q) for q in self.log], o
    def sb_of(self, ss): return LENTPAR * 16 if ss == LENT else ss * 16
    def meter_on(self):
        self.h = self.uc.hook_add(UC_HOOK_CODE, self._cost_hook) if "--cost" in argv else None; self._prev = None; self.cost = 0
    def meter_off(self):
        if self.h: self.uc.hook_del(self.h)

WORDS = "ticks sch_rpend sch_racc k_dsel vid_seg k_vsa mega_t0 mega_imr1 mega_rmask mega_pss".split()
BYTES = "mega_irqr mega_rv sch_fcnt sch_fast mega_irqpend mega_m33n mega_drop".split()
B, Q = M(H + "/base-mega"), M(H + "/new-mega")
BREAKS = {
    "sti": ("mega_svc", b"\xB0\xFB", b"\xB0\xFA"), "capsw": ("mega_svc", b"\x24\x01", b"\x24\x00"),
    "vec": ("mega_svc", b"\x8A\x4E\x13", b"\x8A\x4E\x12"), "regs": ("mega_svc", b"\x26\xC4\x5F\x04", b"\x26\xC4\x5F\x06"),
    "imr": ("mega_svc", b"\x09\xD8", b"\x21\xD8"), "flags": ("mega_svc_back", b"\x31\x46\x1C", b"\x09\x46\x1C"),
    "fbflags": ("mega_svc_fb", b"\x26\x31\x45\x0E", b"\x26\x09\x45\x0E"), "dsel": ("mega_r286", b"\x8C\x1E", b"\x8C\x06"),
    "r286": ("mega_r286", b"\x38\xD8", b"\x38\xF8"),
    "r286stack": ("mega_r286", b"\x2E\x8B\x26", b"\x2E\x8B\x2E"), "ticks": ("mega_svc_back", b"\x42", b"\x4A"),
    "rate": ("mega_svc_back", b"\x83\xD2\x00", b"\x83\xD2\x01"), "nest": ("mega_svc", b"\x01\x58", b"\x00\x58"),
    "r286s": ("mega_svc_lo", b"\x73\x02", b"\x72\x02"),
}
if brk: Q.plant(*BREAKS[brk])
bad = 0; kinds = {}; cost = {}
for i in range(N):
    R = random.Random(seed * 1000003 + i); w = lambda: R.randrange(65536)
    irq = R.random() < .25
    vec = R.choice((0x0A, 0x0B, 0x0D, 0x0F, 0x73)) | 0x100 if irq else R.choice((0x10, 0x10, 0x13, 0x13, 0x13, 0x15, 0x16, 0x1A, 0x11, 0x70))
    stack = R.choice(("low", "low", "low", "lent", "foreign", "onlent"))
    sel = lambda: R.choice((0x10, 0x10, 0x08, 0x4000, 0x6000, 0x6010, HIGH, HIGH, 0))
    cell = lambda: R.choice(((w(), "K"), (w(), 0xF000), (w(), 0x5A04), (w(), 0x4000), (0, 0), (w(), 0xC800)))
    c = dict(vec=vec, stack=stack, tier=R.choice((1, 2)), imr=(R.randrange(256), R.randrange(256)), fdc=R.choice((0, 0, 1, 2)), reinit=R.choice((0, 0, 1, 2)),
             regs={**{x: w() for x in ("ax", "bx", "cx", "dx", "si", "di", "bp")}, "ds": sel(), "es": sel()}, fl=w() & 0x0ED5 | 2, above=R.randbytes(32), tick=R.choice((w(), 0xFFFE, 0x1FFFE)),
             ivt={v: cell() for v in list(range(0x0A, 0x10)) + list(range(0x22, 0x28)) + [0x33, 0x74]},
             b=dict(sch_fast=R.choice((0, 0, 5, 1, 4, 7)), sch_fcnt=R.randrange(1, 9), mega_fdpend=R.randrange(2), mega_fdbusy=R.randrange(2), mou_seen=R.randrange(2), mou_port=R.randrange(5),
                    mou_line=R.choice((8, 0x10)), vid_ndisp=1, vid_kind=R.randrange(3), mega_irqpend=0, mega_m33n=0, mega_irqr=0, mega_capsw=R.randrange(2)),
             w=dict(spk_seg=R.choice((0, 0, 0, 5)), spk_n=w(), sch_rpend=R.choice((0, 0, 3)), sch_rdiv=R.choice((2048, 5000, 65000)), sch_racc=w(), ticks=w()))
    if vec & 255 == 0x13: c["regs"]["ax"] = R.choice((0x0201, 0x0301, 0x0100, 0x0401, 0x0800, 0x0202, 0x1500, 0x0580, 0x0203, 0x0311)); c["regs"]["es"] = R.choice((HIGH, c["regs"]["es"]))
    if c["b"]["sch_fast"] and c["b"]["sch_fast"] != 5: c["b"]["sch_fcnt"] = R.randrange(1, c["b"]["sch_fast"] + 1)
    if R.random() < .5:
        if c["ivt"][0x24][1] != "K": c["ivt"][0x24] = (w(), "K")
    try: x = B.go(c, seed * 31 + i)
    except UcError as e: x = ("UC", str(e), B.log[-1:] )
    try: y = Q.go(c, seed * 31 + i)
    except UcError as e: y = ("UC", str(e), Q.log[-1:])
    kind = (stack, "irq" if irq else "svc", "286" if c["tier"] == 1 else "386", (x[1] if isinstance(x[1], str) else x[1]["stop"] or "back"))
    kinds[kind] = kinds.get(kind, 0) + 1
    t = cost.setdefault(kind, [0, 0, 0]); t[0] += B.cost; t[1] += Q.cost; t[2] += 1
    if x != y or x[0] == "UC" or x[1]["stop"] is None and (x[1]["ip"] != 1 or x[1]["sp"] or not x[1]["pe"]):   # (and the base itself came home)
        bad += 1
        if bad <= 5:
            print("  DIFF", i, kind, "vec %X" % vec)
            if x[0] == "UC" or y[0] == "UC": print("   ", str(x)[:600], "\n   ", str(y)[:600])
            else:
                for p, q in zip(x[0], x[0][:0] + y[0]):
                    if p != q: print("    base", str(p)[:400], "\n    new ", str(q)[:400]); break
                print("   ", len(x[0]), len(y[0]), {z: (x[1][z], y[1][z]) for z in x[1] if x[1][z] != y[1][z]})
for z in sorted(kinds): print("  ", z, kinds[z], "clocks %d -> %d" % (cost[z][0] // cost[z][2], cost[z][1] // cost[z][2]) if "--cost" in argv else "")
print("FAIL %d of %d" % (bad, N) if bad else "ok %d" % N); sys.exit(bool(bad))
