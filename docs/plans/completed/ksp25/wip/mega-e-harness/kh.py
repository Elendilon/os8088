"""ksp25 mega-e: a 16-bit PROTECTED MODE unicorn harness for kern_mega's own
bytes.  Kern(tree, out) assembles <tree>/kernel/kernel.asm (-DKERN_BIG
-DKERN_MEGA, plus a probe section that emits the equates) into <out>, and
Machine(kern) loads .text/.cold/.mega behind a GDT/LDT shaped like
mega_enterf's, so a routine runs with its real selectors."""
import os, re, struct, subprocess, sys
from unicorn import *
from unicorn.x86_const import *

S = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(os.path.dirname(S), "probe.asm")

class Kern:
    def __init__(self, tree, out, defs=()):
        self.tree, self.out = tree, out
        os.makedirs(out, exist_ok=True)
        binf, mapf = os.path.join(out, "out.bin"), os.path.join(out, "kernel.map")
        cmd = ["nasm", "-f", "bin", "-w+error", "-I", "kernel/", "-I", "apps/",
               "-I", "build/megak/", "-DKERN_BIG", "-DKERN_MEGA"] + list(defs) + [
               "--before", "[map all %s]" % mapf, "-o", binf, PROBE]
        r = subprocess.run(cmd, cwd=tree, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("nasm failed in %s:\n%s" % (tree, r.stderr[-3000:]))
        self.bin = open(binf, "rb").read()
        self.secs, self.sym, self.symsec = {}, {}, {}
        txt = open(mapf).read()
        m = re.search(r"-- Sections \(summary\) -+\n\n.*?\n(.*?)\n\n", txt, re.S)
        for l in m.group(1).splitlines():
            f = l.split()
            self.secs[f[5]] = dict(vstart=int(f[0], 16), start=int(f[1], 16),
                                   stop=int(f[2], 16), length=int(f[3], 16), cls=f[4])
        for sm in re.finditer(r"---- Section (\S+) -+\n\nReal\s+Virtual\s+Name\n(.*?)(?=\n\n|\Z)", txt, re.S):
            sec = sm.group(1)
            for l in sm.group(2).splitlines():
                f = l.split()
                if len(f) == 3:
                    self.sym[f[2]] = int(f[1], 16)
                    self.symsec[f[2]] = sec
        z = self.secs[".zprobe"]
        b = self.bin[z["start"]:z["stop"]]
        self.c = {}
        i = 0
        while i < len(b):
            j = b.index(b"\0", i)
            self.c[b[i:j].decode()] = struct.unpack_from("<I", b, j + 1)[0]
            i = j + 5
    def sec_bytes(self, name):
        s = self.secs[name]
        return self.bin[s["start"]:s["stop"]]
    def size(self, name):
        """bytes from a top-level label to the next top-level label in its section"""
        sec = self.symsec[name]
        a = self.sym[name]
        nxt = min((v for k, v in self.sym.items()
                   if self.symsec[k] == sec and v > a and "." not in k), default=None)
        return nxt - a if nxt else None

GDT_LIN  = 0x1100000          # the tables' block (the LDT on the GDT's base)
MXT_LIN  = 0x1120000          # the tables' tail
STOP_OFF = 0xFFF0             # in KERNEL_SEG: the harness's return landing
MEMSZ    = 0x1400000          # 20MB

class Fault(Exception):
    pass

class Machine:
    def __init__(self, k, ldt_entries=64, pool_kb=2048):
        self.k = k
        c = k.c
        self.uc = uc = Uc(UC_ARCH_X86, UC_MODE_32)
        uc.mem_map(0, MEMSZ)
        self.kbase = c["KERNEL_SEG"] * 16
        self.cbase = c["COLD_SEG"] * 16
        self.lbase = 0x1000000       # LOW_SEG, by selector: a 64KB segment of its own here
        self.mbase = c["MEGA_RAM"] * 16
        t = k.secs[".text"]
        uc.mem_write(self.kbase + t["vstart"], k.sec_bytes(".text"))
        cd = k.secs[".cold"]
        uc.mem_write(self.cbase + cd["vstart"], k.sec_bytes(".cold"))
        mg = k.secs[".mega"]
        uc.mem_write(self.mbase + mg["vstart"], k.sec_bytes(".mega"))
        self.ldte = (c["MEGA_LDT_FREE0"] + ldt_entries) * 8
        self.pool_kb = pool_kb
        self.image = None
        # ---- the GDT, as mega_enterf's .boot leaves it --------------------
        self.gdt = bytearray(self.ldte)
        def put(sel, base, acc=0x92, limit=0xFFFF):
            struct.pack_into("<HHBBBB", self.gdt, sel & ~7, limit, base & 0xFFFF,
                             (base >> 16) & 0xFF, acc, 0, base >> 24)
        self.put = put
        for i in range(8, (c["COLD_SEG"] >> 3) + 1):
            put(i * 8, i * 128, 0x92)
        put(c["KERNEL_SEG"], self.kbase, 0x9A)
        put(c["LOW_SEG"], self.lbase, 0x92)
        put(c["COLD_SEG"], self.cbase, 0x9A)
        put(c["MEGA_SEL_LOW0"], 0)
        put(c["MEGA_SEL_KDATA"], self.kbase)
        put(0x18, GDT_LIN, 0x82, self.ldte - 1)          # the LDT's own
        put(c["MEGA_SEL_WIN"], GDT_LIN)
        put(c["MEGA_SEL_CODE"], self.mbase, 0x9A)
        put(c["MEGA_SEL_MXT"], MXT_LIN, 0x92, c["MEGA_MXT_SIZE"] - 1)
        put(c["MEGA_SEL_LDTD"], GDT_LIN, 0x92, self.ldte - 1)
        self.gdt0 = bytes(self.gdt)
        uc.mem_write(GDT_LIN, self.gdt0)
        uc.reg_write(UC_X86_REG_GDTR, (0, GDT_LIN, c["MEGA_GDT_N"] * 8 - 1, 0))
        uc.reg_write(UC_X86_REG_CR0, uc.reg_read(UC_X86_REG_CR0) | 1)
        uc.reg_write(UC_X86_REG_LDTR, (0x18, GDT_LIN, self.ldte - 1, 0x82))
        # the landing: hlt at KERNEL_SEG:STOP_OFF, and a far landing beside it
        uc.mem_write(self.kbase + STOP_OFF, b"\xF4\xF4\xF4\xF4")
        self.fault = None
        uc.hook_add(UC_HOOK_INTR, self._intr)
        uc.hook_add(UC_HOOK_MEM_INVALID, self._inv)
        self.hooks = {}
        self.trace = []
        self.icount = 0
        self.code_hook = uc.hook_add(UC_HOOK_CODE, self._code)
        self.base_image = None

    def _intr(self, uc, intno, ud):
        self.fault = "int %d at %04X:%04X" % (intno, uc.reg_read(UC_X86_REG_CS), uc.reg_read(UC_X86_REG_IP))
        uc.emu_stop()
    def _inv(self, uc, acc, addr, size, val, ud):
        self.fault = "bad memory access %x" % addr
        return False
    def _code(self, uc, addr, size, ud):
        self.icount += 1
        h = self.hooks.get(addr)
        if h:
            h(self, addr)

    # ---- addresses -------------------------------------------------------
    def lin(self, name, off=0):
        k = self.k
        sec = k.symsec[name]
        v = k.sym[name] + off
        if sec in (".text", ".bss"):
            return self.kbase + v
        if sec == ".lowbss":
            return self.lbase + v
        if sec == ".cold":
            return self.cbase + v
        if sec == ".mega":
            return self.mbase + v
        raise KeyError(name + " in " + sec)
    def w8(self, name, v, off=0):  self.uc.mem_write(self.lin(name, off), bytes([v & 0xFF]))
    def w16(self, name, v, off=0): self.uc.mem_write(self.lin(name, off), struct.pack("<H", v & 0xFFFF))
    def r8(self, name, off=0):  return self.uc.mem_read(self.lin(name, off), 1)[0]
    def r16(self, name, off=0): return struct.unpack("<H", self.uc.mem_read(self.lin(name, off), 2))[0]
    def rd(self, lin, n): return bytes(self.uc.mem_read(lin, n))
    def wr(self, lin, b): self.uc.mem_write(lin, bytes(b))

    def hook(self, name, fn):
        """fn(machine, addr) runs when execution reaches NAME"""
        self.hooks[self.lin(name)] = fn
    def hook_ret(self, name, far=False, fn=None):
        """NAME returns at once (near or far) after fn(machine)"""
        uc = self.uc
        def h(m, addr):
            if fn: fn(m)
            sp = uc.reg_read(UC_X86_REG_SP)
            ssb = m.lbase
            ip, = struct.unpack("<H", uc.mem_read(ssb + sp, 2))
            if far:
                cs, = struct.unpack("<H", uc.mem_read(ssb + sp + 2, 2))
                uc.reg_write(UC_X86_REG_SP, (sp + 4) & 0xFFFF)
                uc.reg_write(UC_X86_REG_CS, cs)
            else:
                uc.reg_write(UC_X86_REG_SP, (sp + 2) & 0xFFFF)
            uc.reg_write(UC_X86_REG_IP, ip)
        self.hooks[self.lin(name)] = h

    REGS = dict(ax=UC_X86_REG_AX, bx=UC_X86_REG_BX, cx=UC_X86_REG_CX, dx=UC_X86_REG_DX,
                si=UC_X86_REG_SI, di=UC_X86_REG_DI, bp=UC_X86_REG_BP, sp=UC_X86_REG_SP,
                ds=UC_X86_REG_DS, es=UC_X86_REG_ES, ss=UC_X86_REG_SS, cs=UC_X86_REG_CS,
                fl=UC_X86_REG_EFLAGS)

    def call(self, name, regs, far=False, sp=0xE000, maxins=2000000, flags=0x202):
        """run NAME to its return.  regs: dict of 16-bit registers (ds, es
        selectors included).  -> dict of registers and 'fl'; raises Fault."""
        uc, k, c = self.uc, self.k, self.k.c
        sec = k.symsec[name]
        cs = {".text": c["KERNEL_SEG"], ".cold": c["COLD_SEG"], ".mega": c["MEGA_SEL_CODE"]}[sec]
        uc.reg_write(UC_X86_REG_SS, c["LOW_SEG"])
        uc.reg_write(UC_X86_REG_DS, regs.get("ds", c["MEGA_SEL_KDATA"]))
        uc.reg_write(UC_X86_REG_ES, regs.get("es", c["MEGA_SEL_KDATA"]))
        for r in ("ax", "bx", "cx", "dx", "si", "di", "bp"):
            uc.reg_write(self.REGS[r], regs.get(r, 0xDEAD ^ (ord(r[0]) << 8 | ord(r[1]))))
        uc.reg_write(UC_X86_REG_EFLAGS, regs.get("fl", flags))
        # the return: far to KERNEL_SEG:STOP_OFF, or near to STOP_OFF in the
        # routine's own segment (a hlt planted there)
        if far:
            sp -= 4
            uc.mem_write(self.lbase + sp, struct.pack("<HH", STOP_OFF, c["KERNEL_SEG"]))
            stop = self.kbase + STOP_OFF
        else:
            sp -= 2
            uc.mem_write(self.lbase + sp, struct.pack("<H", STOP_OFF))
            base = {".text": self.kbase, ".cold": self.cbase, ".mega": self.mbase}[sec]
            stop = base + STOP_OFF
            uc.mem_write(stop, b"\xF4")
        uc.reg_write(UC_X86_REG_ESP, sp)
        uc.reg_write(UC_X86_REG_CS, cs)
        self.fault = None
        self.icount = 0
        self.stop = stop
        self.minsp = sp
        old = self.hooks.get(stop)
        self.hooks[stop] = lambda m, a: uc.emu_stop()
        try:
            uc.emu_start(k.sym[name], 0, count=maxins)
        except UcError as e:
            self.fault = self.fault or ("%s at %04X:%04X" % (e, uc.reg_read(UC_X86_REG_CS), uc.reg_read(UC_X86_REG_IP)))
        finally:
            if old: self.hooks[stop] = old
            else: del self.hooks[stop]
        if self.fault:
            raise Fault(self.fault)
        ip = uc.reg_read(UC_X86_REG_IP)
        csn = uc.reg_read(UC_X86_REG_CS)
        if ip != STOP_OFF:
            raise Fault("did not return (%d instructions, at %04X:%04X)" % (self.icount, csn, ip))
        out = {r: uc.reg_read(v) & 0xFFFF for r, v in self.REGS.items()}
        return out
