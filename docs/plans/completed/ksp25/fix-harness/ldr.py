#!/usr/bin/env python3
"""ldr.py - run os8088's loader (boot sector -> stage 2 -> handoff) in unicorn against a built disk image,
then drive the splash's kernel-side entries.  Scratch harness for ksp25/boot.

    M = Mach(tree, img, sub, adapter='vga', memkb=640, cpu8088=True, bios='good')
    M.boot()            -> runs to the handoff (CS:IP = KERNEL_SEG:0)
    M.result()          -> dict of what the loader did
"""
import re, struct, sys, os, hashlib
from unicorn import *
from unicorn.x86_const import *

R = dict(ax=UC_X86_REG_AX, bx=UC_X86_REG_BX, cx=UC_X86_REG_CX, dx=UC_X86_REG_DX, si=UC_X86_REG_SI, di=UC_X86_REG_DI,
         bp=UC_X86_REG_BP, sp=UC_X86_REG_SP, ds=UC_X86_REG_DS, es=UC_X86_REG_ES, ss=UC_X86_REG_SS, cs=UC_X86_REG_CS,
         fl=UC_X86_REG_EFLAGS, ip=UC_X86_REG_IP)

def mapsyms(path):
    """name -> (section, vaddr); plus equates"""
    sec = None; out = {}; equ = {}
    for l in open(path, errors="replace"):
        m = re.match(r'---- Section (\S+) ', l)
        if m: sec = m.group(1); continue
        m = re.match(r'\s+([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)\s*$', l)
        if m and sec: out[m.group(3)] = (sec, int(m.group(2), 16)); continue
        m = re.match(r'([0-9A-F]{8})\s+(\S+)\s*$', l)
        if m: equ[m.group(2)] = int(m.group(1), 16)
    return out, equ

class Mach:
    def __init__(self, tree, img, sub="", adapter="vga", memkb=640, cpu8088=True, bios="good", tick_per_read=3, binpath=None, mappath=None):
        self.tree, self.sub = tree, sub
        bd = os.path.join(tree, "build", sub)
        self.bd = bd
        self.mappath = mappath or os.path.join(bd, "kernel.map")
        self.binpath = binpath or os.path.join(bd, "kernel.bin")
        self.sym, self.equ = mapsyms(self.mappath)
        if img:
            self.img = open(os.path.join(tree, "build", img), "rb").read()
            d = self.img
            self.spt = struct.unpack("<H", d[24:26])[0]; self.heads = struct.unpack("<H", d[26:28])[0]
        else:
            d = bytes(512)
        self.adapter, self.memkb, self.cpu8088, self.bios = adapter, memkb, cpu8088, bios
        self.tick_per_read = tick_per_read
        self.KSEG = self.equ["KERNEL_SEG"]; self.BLOB = self.equ["BLOB_SEG_AT"]
        u = self.u = Uc(UC_ARCH_X86, UC_MODE_16)
        u.mem_map(0, 0x110000)
        # ROM: DPT at F000:EFC7, fonts at C000:1000 (EGA+) and F000:FA6E (PC)
        self.w(0xF000, 0xEFC7, bytes([0xDF, 0x02, 0x25, 0x02, 8, 0x2A, 0xFF, 0x50, 0xF6, 0x0F, 0x08]))
        u.mem_write(0x78, struct.pack("<HH", 0xEFC7, 0xF000))
        rnd = hashlib.sha256(b"font").digest()
        font = bytes((rnd[i % 32] * (i // 7 + 3) + i) & 0xFF for i in range(2048))
        self.w(0xC000, 0x1000, font); self.w(0xF000, 0xFA6E, font[:1024])
        u.mem_write(0x46C, struct.pack("<H", 0x1234))
        u.mem_write(0x7C00, d[:512])
        self.log13 = []; self.log10 = []; self.tty = ""; self.outs = []; self.ins = []; self.frun = []
        self.vga_mask = 0xFF; self.vga_latch = 0; self.vga = bytearray(0x10000); self.vga_on = False
        self.halted = False; self.handoff = False
        u.hook_add(UC_HOOK_INTR, self._intr)
        u.hook_add(UC_HOOK_INSN, self._out, None, 1, 0, UC_X86_INS_OUT)
        u.hook_add(UC_HOOK_INSN, self._in, None, 1, 0, UC_X86_INS_IN)
        u.hook_add(UC_HOOK_MEM_WRITE, self._vw, None, 0xA0000, 0xAFFFF)
        u.hook_add(UC_HOOK_MEM_READ, self._vr, None, 0xA0000, 0xAFFFF)
        self.stops = {}
    # --- helpers
    def w(self, seg, off, data): self.u.mem_write(seg * 16 + off, bytes(data))
    def rd(self, seg, off, n): return bytes(self.u.mem_read(seg * 16 + off, n))
    def r(self, n): return self.u.reg_read(R[n])
    def s(self, n, v): self.u.reg_write(R[n], v)
    def cf(self, v):
        f = self.r("fl"); self.s("fl", (f | 1) if v else (f & ~1))
    # --- VGA: one plane stands for four (the splash writes all of them alike)
    def _vw(self, u, access, addr, size, value, ud):
        for i in range(size):
            b = (value >> (8 * i)) & 0xFF
            a = (addr + i) & 0xFFFF
            self.vga[a] = (b & self.vga_mask) | (self.vga_latch & ~self.vga_mask & 0xFF)
    def _vr(self, u, access, addr, size, value, ud):
        self.vga_latch = self.vga[addr & 0xFFFF]
    def _out(self, u, port, size, value, ud):
        self.outs.append((port, size, value))
        if port == 0x3CE and size == 2 and (value & 0xFF) == 8: self.vga_mask = value >> 8
        if port == 0x3CE and size == 1: self._gci = value
        if port == 0x3CF and size == 1 and getattr(self, "_gci", 0) == 8: self.vga_mask = value
    def _in(self, u, port, size, ud):
        self.ins.append(port)
        return 0xFF
    # --- BIOS
    def _intr(self, u, intno, ud):
        ax = self.r("ax"); ah, al = ax >> 8, ax & 0xFF
        if intno == 0x12:
            self.s("ax", self.memkb)
        elif intno == 0x11:
            self.s("ax", {"herc": 0x30, "mda": 0x30, "egamono": 0x30}.get(self.adapter, 0x20) | 0x4001)
        elif intno == 0x10:
            self._int10(ah, al)
        elif intno == 0x13:
            self._int13(ah, al)
        else:
            self.log10.append(("int", intno, ax))
    def _int10(self, ah, al):
        ad = self.adapter
        if ah == 0x0E:
            self.tty += chr(al)
        elif ah == 0x00:
            self.log10.append(("mode", al))
            if al in (0x12, 0x10, 0x11): self.vga = bytearray(0x10000); self.vga_mask = 0xFF
        elif ah == 0x01:
            self.log10.append(("cursor", self.r("cx")))
        elif ah == 0x1A and al == 0:
            if ad == "vga": self.s("ax", 0x1A1A); self.s("bx", 0x0008)
            elif ad == "mcga": self.s("ax", 0x1A1A); self.s("bx", 0x000C)
            elif ad == "vgamono": self.s("ax", 0x1A1A); self.s("bx", 0x0801)
        elif ah == 0x12 and (self.r("bx") & 0xFF) == 0x10:
            if ad in ("vga", "ega", "vgamono"): self.s("bx", 0x0003)
            elif ad == "ega64": self.s("bx", 0x0000)
            elif ad == "egamono": self.s("bx", 0x0103)
        elif ah == 0x11 and al == 0x30:
            if ad in ("vga", "ega", "ega64", "egamono", "mcga", "vgamono"):
                self.s("es", 0xC000); self.s("bp", 0x1000); self.s("cx", 8); self.s("dx", 0x18)
        else:
            self.log10.append(("int10", ah, al, self.r("bx")))
    def _int13(self, ah, al):
        u = self.u
        if ah == 0:
            self.log13.append(("reset",)); self.cf(0); return
        if ah != 2:
            self.log13.append(("other", ah)); self.cf(1); return
        cx, dx = self.r("cx"), self.r("dx")
        cyl, sec, head, drv = cx >> 8, cx & 0x3F, dx >> 8, dx & 0xFF
        es, bx = self.r("es"), self.r("bx")
        lin = es * 16 + bx
        t = struct.unpack("<H", self.u.mem_read(0x46C, 2))[0]
        u.mem_write(0x46C, struct.pack("<H", (t + self.tick_per_read) & 0xFFFF))
        lba = (cyl * self.heads + head) * self.spt + sec - 1
        self.log13.append(("read", lba, al, lin))
        if drv != 0 or sec < 1 or sec > self.spt or head >= self.heads or al == 0:
            self.s("ax", 0x0100); self.cf(1); return
        if (lin & 0xFFFF) + al * 512 > 0x10000:
            self.s("ax", 0x0900); self.cf(1); self.log13.append(("ERR09",)); return
        if (head * self.spt + sec - 1) + al > self.heads * self.spt:
            self.s("ax", 0x0400); self.cf(1); self.log13.append(("ERR04",)); return
        if self.bios == "nomt" and sec - 1 + al > self.spt:
            self.s("ax", 0x0400); self.cf(1); self.log13.append(("ERR04mt",)); return
        data = bytearray()
        for i in range(al):
            s0 = sec - 1 + i
            if self.spt == 9 and head == 0 and s0 >= 8 and (self.bios == "eot8" or self.bios == "eot8b" and sec - 1 + al > 9):
                # a ROM that keeps EOT = 8: flips a sector early and answers CF = 0
                l2 = (cyl * self.heads + 1) * self.spt + (s0 - 8)
            else:
                l2 = lba + i
            data += self.img[l2 * 512:(l2 + 1) * 512]
        u.mem_write(lin, bytes(data))
        self.s("ax", al if self.bios != "al1" else 1); self.cf(0)
    # --- run
    def run(self, cs, ip, stop, maxins=6_000_000):
        """run from cs:ip until linear `stop` is about to execute"""
        u = self.u
        self.s("cs", cs)
        try:
            u.emu_start(cs * 16 + ip, stop, count=maxins)
        except UcError as e:
            self.err = "%s at %04X:%04X" % (e, self.r("cs"), self.r("ip"))
            return False
        return (self.r("cs") * 16 + self.r("ip")) == stop
    def boot(self):
        u = self.u
        self.s("dx", 0); self.s("ss", 0); self.s("sp", 0x7C00); self.s("ds", 0); self.s("es", 0)
        if self.cpu8088:
            # the 8086/8088 pushes SP after the decrement: fix the word `push sp` left, at the `pop ax` behind it
            blob = self.kfile()[:self.equ["BOOT2_PAD"]]
            i = max(blob.find(bytes([0x54, 0x58, 0x2B, 0xC4])), blob.find(bytes([0x54, 0x58, 0x29, 0xE0])))
            if i >= 0:
                def fix(u, addr, size, ud):
                    ss, sp = u.reg_read(R["ss"]), u.reg_read(R["sp"])
                    v = struct.unpack("<H", u.mem_read(ss * 16 + sp, 2))[0]
                    u.mem_write(ss * 16 + sp, struct.pack("<H", (v - 2) & 0xFFFF))
                a = self.BLOB * 16 + i + 1
                u.hook_add(UC_HOOK_CODE, fix, None, a, a)
        ok = self.run(0, 0x7C00, self.KSEG * 16, 60_000_000)
        self.handoff = ok
        return ok
    def kfile(self):
        """KERNEL.SYS out of the image's root directory"""
        d = self.img
        bps = 512; spc = d[13]; res = struct.unpack("<H", d[14:16])[0]; nfat = d[16]
        rootn = struct.unpack("<H", d[17:19])[0]; fatsz = struct.unpack("<H", d[22:24])[0]
        rootlba = res + nfat * fatsz; datalba = rootlba + (rootn * 32 + 511) // 512
        for i in range(rootn):
            e = d[rootlba * 512 + i * 32: rootlba * 512 + i * 32 + 32]
            if e[0:11] == b"KERNEL  SYS":
                st = datalba + (struct.unpack("<H", e[26:28])[0] - 2) * spc
                n = struct.unpack("<I", e[28:32])[0]
                return d[st * 512: st * 512 + n]
        raise SystemExit("no KERNEL.SYS")
    # --- symbols
    def addr(self, name):
        sec, v = self.sym[name]
        return sec, v
    def kvar(self, name, n=1):
        sec, v = self.sym[name]
        seg = {".text": self.KSEG, ".bss": self.KSEG, ".boot2": self.BLOB}[sec]
        b = self.rd(seg, v, n)
        return int.from_bytes(b, "little")
    def fb(self):
        """the framebuffer, whichever card: (kind, bytes)"""
        kind = self.kvar("vid_kind")
        seg = self.kvar("vid_seg", 2)
        if seg == 0xA000: return kind, bytes(self.vga)
        return kind, self.rd(seg, 0, 0x8000)
    def farcall(self, seg, off, regs=None, maxins=20_000_000):
        """far-call seg:off on a scratch stack; returns True if it came back"""
        u = self.u
        for k, v in (regs or {}).items(): self.s(k, v)
        ss, sp = self.r("ss"), self.r("sp")
        sp = (sp - 4) & 0xFFFF
        u.mem_write(ss * 16 + sp, struct.pack("<HH", 0xFFF0, 0xF000))
        self.s("sp", sp)
        self.w(0xF000, 0xFFF0, b"\xF4")
        return self.run(seg, off, 0xF0000 + 0xFFF0, maxins)
