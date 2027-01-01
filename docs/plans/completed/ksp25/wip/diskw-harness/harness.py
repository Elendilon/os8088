"""ksp25 diskw: a unicorn harness over two assembled kernels (base and tip).
Each K loads one kernel's bin + map; routines are run in real mode with the
kernel's own segment constants, external routines stubbed by a HLT at their
entry and a Python handler that models them."""
import re, struct, sys
from unicorn import *
from unicorn.x86_const import *

S = "/home/user/ksp25/scratch/diskw"
SEGSEC = {".text": "KERNEL_SEG", ".bss": "KERNEL_SEG", ".cold": "COLD_SEG",
          ".lowbss": "LOW_SEG"}
R = dict(ax=UC_X86_REG_AX, bx=UC_X86_REG_BX, cx=UC_X86_REG_CX, dx=UC_X86_REG_DX,
         si=UC_X86_REG_SI, di=UC_X86_REG_DI, bp=UC_X86_REG_BP, sp=UC_X86_REG_SP,
         ip=UC_X86_REG_IP, cs=UC_X86_REG_CS, ds=UC_X86_REG_DS, es=UC_X86_REG_ES,
         ss=UC_X86_REG_SS, fl=UC_X86_REG_EFLAGS)

class Unexpected(Exception): pass

class K:
    def __init__(self, tag, kern):
        self.tag, self.kern = tag, kern
        self.bin = open("%s/%s/%s.bin" % (S, tag, kern), "rb").read()
        self.secs, self.equ, self.sym = {}, {}, {}
        sec = None; mode = 0
        for line in open("%s/%s/%s.map" % (S, tag, kern)):
            if line.startswith("-- Sections (summary)"): mode = 1; continue
            if line.startswith("-- Sections (detailed)"): mode = 2; continue
            if line.startswith("-- Symbols"): mode = 3; continue
            if mode == 1:
                m = re.match(r"\s*([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+(\w+)\s+(\S+)", line)
                if m:
                    self.secs[m.group(6)] = dict(vstart=int(m.group(1), 16), start=int(m.group(2), 16),
                                                 length=int(m.group(4), 16), cls=m.group(5))
            elif mode == 3:
                m = re.match(r"---- Section (\S+) ", line)
                if m: sec = m.group(1); continue
                if line.startswith("---- No Section"): sec = None; continue
                m = re.match(r"\s*([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)\s*$", line)
                if m and sec: self.sym[m.group(3)] = (sec, int(m.group(2), 16)); continue
                m = re.match(r"\s*([0-9A-F]+)\s+(\S+)\s*$", line)
                if m and sec is None: self.equ[m.group(2)] = int(m.group(1), 16)
        self.KS, self.CS, self.LS = self.equ["KERNEL_SEG"], self.equ["COLD_SEG"], self.equ["LOW_SEG"]
        self.reset()

    def seg(self, name):
        sec, v = self.sym[name]
        return self.equ[SEGSEC[sec]]
    def off(self, name):
        return self.sym[name][1]
    def lin(self, name):
        return self.seg(name) * 16 + self.off(name)
    def has(self, name): return name in self.sym

    def reset(self):
        self.uc = Uc(UC_ARCH_X86, UC_MODE_16)
        self.uc.mem_map(0, 0x200000)
        for n in (".text", ".cold"):
            s = self.secs[n]
            base = self.equ[SEGSEC[n]] * 16 + s["vstart"]
            self.uc.mem_write(base, self.bin[s["start"]:s["start"] + s["length"]])
        self.stubs = {}
        self.trace = []
        self.STOPSEG, self.STOPOFF = 0xF000, 0x0010   # a HLT nothing else uses
        self.uc.mem_write(self.STOPSEG * 16 + self.STOPOFF, b"\xF4")
        self.uc.mem_write(self.CS * 16 + 0x0010, b"\xF4")  # near stop, in COLD_SEG
        self.NSTOP = 0x0010

    # --- memory, by symbol
    def rb(self, name, n=1, o=0): return bytes(self.uc.mem_read(self.lin(name) + o, n))
    def rw(self, name, o=0): return struct.unpack("<H", self.rb(name, 2, o))[0]
    def wb(self, name, data, o=0):
        if isinstance(data, int): data = bytes([data & 0xFF])
        self.uc.mem_write(self.lin(name) + o, bytes(data))
    def ww(self, name, v, o=0): self.wb(name, struct.pack("<H", v & 0xFFFF), o)
    def mem(self, seg, off, n): return bytes(self.uc.mem_read(seg * 16 + off, n))
    def wmem(self, seg, off, data): self.uc.mem_write(seg * 16 + off, bytes(data))
    def r(self, n): return self.uc.reg_read(R[n]) & 0xFFFF
    def w(self, n, v): self.uc.reg_write(R[n], v & 0xFFFF)
    def cf(self): return self.r("fl") & 1
    def zf(self): return (self.r("fl") >> 6) & 1
    def setf(self, cf=None, zf=None):
        f = self.r("fl")
        if cf is not None: f = (f & ~1) | (1 if cf else 0)
        if zf is not None: f = (f & ~0x40) | (0x40 if zf else 0)
        self.w("fl", f)
    def push(self, v):
        sp = (self.r("sp") - 2) & 0xFFFF; self.w("sp", sp)
        self.wmem(self.r("ss"), sp, struct.pack("<H", v & 0xFFFF))
    def pop(self):
        sp = self.r("sp"); v = struct.unpack("<H", self.mem(self.r("ss"), sp, 2))[0]
        self.w("sp", (sp + 2) & 0xFFFF); return v

    def stub(self, name, fn=None, far=False):
        if not self.has(name): return
        a = self.lin(name)
        self.uc.mem_write(a, b"\xF4")
        self.stubs[a] = (name, fn, far)

    def run(self, entry, far=False, limit=2000000, **regs):
        self.w("ds", self.KS); self.w("ss", self.LS); self.w("es", regs.pop("es", self.LS))
        self.w("sp", 0xFE00); self.w("fl", regs.pop("fl", 0x0002))
        for k, v in regs.items(): self.w(k, v)
        if far:
            self.push(self.STOPSEG); self.push(self.STOPOFF)
        else:
            self.push(self.NSTOP)
        cs, ip = self.seg(entry), self.off(entry)
        self.sp0 = self.r("sp")
        n = 0
        while True:
            self.w("cs", cs)
            try:
                self.uc.emu_start(cs * 16 + ip, 0x1FFFFF, count=limit)
            except UcError as e:
                raise Unexpected("%s: %s at %04X:%04X" % (self.tag, e, self.r("cs"), self.r("ip")))
            cs, ip = self.r("cs"), self.r("ip")
            a = (cs * 16 + ip - 1) & 0xFFFFF
            if (cs, ip - 1) in ((self.STOPSEG, self.STOPOFF), (self.CS, self.NSTOP)):
                return
            if a not in self.stubs:
                raise Unexpected("%s: stopped at %04X:%04X (no stub)" % (self.tag, cs, ip - 1))
            name, fn, isfar = self.stubs[a]
            act = fn(self) if fn else None
            if act == "stay":           # the handler set CS:IP itself
                cs, ip = self.r("cs"), self.r("ip")
            elif isfar:
                ip = self.pop(); cs = self.pop()
            else:
                ip = self.pop()
            n += 1
            if n > 200000: raise Unexpected("%s: too many stub calls" % self.tag)

def pair(kern, tip="t1"):
    return K("base", kern), K(tip, kern)
