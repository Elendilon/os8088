#!/usr/bin/env python3
"""kh.py - run os8088 kernel routines under unicorn, straight off an assembled
image and its `[map all]` map (ksp25/mem's equivalence harness).

    k = K("/path/prefix")          # prefix.bin + prefix.map
    r = k.call("mem_claim_x", ax=4, bx=0xFF07)      # near or far by kind=
    r["ax"], r["cf"]

Sections are placed where the running kernel has them: .text/.bss/.vga in
KERNEL_SEG, .cold in COLD_SEG, .lowbss in LOW_SEG (the map's own equates).
"""
import re, struct
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_INTR, UC_HOOK_CODE, UcError
from unicorn.x86_const import *

REG = dict(ax=UC_X86_REG_AX, bx=UC_X86_REG_BX, cx=UC_X86_REG_CX, dx=UC_X86_REG_DX,
           si=UC_X86_REG_SI, di=UC_X86_REG_DI, bp=UC_X86_REG_BP, sp=UC_X86_REG_SP,
           ds=UC_X86_REG_DS, es=UC_X86_REG_ES, ss=UC_X86_REG_SS, cs=UC_X86_REG_CS,
           ip=UC_X86_REG_IP, fl=UC_X86_REG_EFLAGS)

SEG_OF = {".text": "KERNEL_SEG", ".bss": "KERNEL_SEG", ".vga": "KERNEL_SEG",
          ".cold": "COLD_SEG", ".lowbss": "LOW_SEG"}


class K:
    def __init__(self, prefix):
        self.prefix = prefix
        self.bin = open(prefix + ".bin", "rb").read()
        self.sec, self.equ, self.sym = {}, {}, {}
        self._parse(prefix + ".map")
        self.kseg = self.equ["KERNEL_SEG"]
        self.cseg = self.equ["COLD_SEG"]
        self.lseg = self.equ["LOW_SEG"]
        self.uc = None
        self.icount = 0
        self.reset()

    def _parse(self, path):
        sec = None
        mode = 0
        for ln in open(path):
            if ln.startswith("-- Sections (summary)"):
                mode = 1; continue
            if ln.startswith("-- Sections (detailed)"):
                mode = 2; continue
            if ln.startswith("-- Symbols"):
                mode = 3; continue
            if mode == 1:
                m = re.match(r"^\s*([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)\s+(\S+)\s*$", ln)
                if m:
                    self.sec[m.group(6)] = dict(vstart=int(m.group(1), 16), start=int(m.group(2), 16),
                                                length=int(m.group(4), 16), cls=m.group(5))
            m = re.match(r"^---- (No Section|Section (\S+)) -", ln)
            if m and mode >= 2:
                sec = m.group(2) or "-"
                continue
            if mode >= 2 and sec == "-":
                m = re.match(r"^([0-9A-F]+)\s+(\S+)\s*$", ln)
                if m:
                    self.equ[m.group(2)] = int(m.group(1), 16)
            elif mode >= 2 and sec:
                m = re.match(r"^\s*([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)\s*$", ln)
                if m:
                    self.sym[m.group(3)] = (sec, int(m.group(2), 16))

    def segname(self, name):
        return SEG_OF[self.sym[name][0]]

    def seg(self, name):
        return self.equ[self.segname(name)]

    def off(self, name):
        return self.sym[name][1]

    def lin(self, name):
        return self.seg(name) * 16 + self.off(name)

    def has(self, name):
        return name in self.sym

    # ---- the machine -------------------------------------------------------
    def reset(self):
        uc = Uc(UC_ARCH_X86, UC_MODE_16)
        uc.mem_map(0, 0x110000)
        for nm, s in self.sec.items():
            if nm in SEG_OF and s["cls"] == "progbits":
                base = self.equ[SEG_OF[nm]] * 16 + s["vstart"]
                uc.mem_write(base, self.bin[s["start"]:s["start"] + s["length"]])
        # the rare door's vector (sched.inc hooks it at boot)
        if "os88_door" in self.sym:
            uc.mem_write(0x81 * 4, struct.pack("<HH", self.off("os88_door"), self.kseg))
        # halts: one far, one per code segment
        self.hfar = (0x0050, 0x0000)
        uc.mem_write(0x500, b"\xF4")
        c = self.sec[".cold"]
        self.hcold = c["vstart"] + c["length"] + 8
        uc.mem_write(self.cseg * 16 + self.hcold, b"\xF4")
        # KERNEL_SEG: the pad under .cold, else the first API cell
        top = self.cseg * 16 + c["vstart"]
        used = 0
        for nm in (".text", ".bss", ".vga"):
            if nm in self.sec:
                s = self.sec[nm]
                used = max(used, self.kseg * 16 + s["vstart"] + s["length"])
        if ".lowbss" in self.sec:
            s = self.sec[".lowbss"]
            used = max(used, self.lseg * 16 + s["vstart"] + s["length"])
        if top - used >= 2:
            self.htext = used + 1 - self.kseg * 16
        else:
            self.htext = 0
        uc.mem_write(self.kseg * 16 + self.htext, b"\xF4")
        uc.hook_add(UC_HOOK_INTR, self._intr)
        self.uc = uc
        self.icount = 0

    def _push(self, v):
        uc = self.uc
        sp = (uc.reg_read(UC_X86_REG_SP) - 2) & 0xFFFF
        uc.reg_write(UC_X86_REG_SP, sp)
        uc.mem_write(uc.reg_read(UC_X86_REG_SS) * 16 + sp, struct.pack("<H", v & 0xFFFF))

    def _intr(self, uc, intno, ud):
        # a software `int n` in real mode: FLAGS, CS, IP, then the vector
        fl = uc.reg_read(UC_X86_REG_EFLAGS) & 0xFFFF
        self._push(fl)
        self._push(uc.reg_read(UC_X86_REG_CS))
        self._push(uc.reg_read(UC_X86_REG_IP))
        off, seg = struct.unpack("<HH", uc.mem_read(intno * 4, 4))
        uc.reg_write(UC_X86_REG_EFLAGS, fl & ~0x0300)
        uc.reg_write(UC_X86_REG_CS, seg)
        uc.reg_write(UC_X86_REG_IP, off)

    # ---- memory ------------------------------------------------------------
    def rb(self, a, n=1):
        return bytes(self.uc.mem_read(a, n))

    def rw(self, a):
        return struct.unpack("<H", self.uc.mem_read(a, 2))[0]

    def wb(self, a, v):
        self.uc.mem_write(a, bytes([v & 0xFF]))

    def ww(self, a, v):
        self.uc.mem_write(a, struct.pack("<H", v & 0xFFFF))

    def gw(self, name, d=0):
        return self.rw(self.lin(name) + d)

    def gb(self, name, d=0):
        return self.rb(self.lin(name) + d)[0]

    def sw(self, name, v, d=0):
        self.ww(self.lin(name) + d, v)

    def sb(self, name, v, d=0):
        self.wb(self.lin(name) + d, v)

    # ---- calls -------------------------------------------------------------
    def call(self, name, kind=None, limit=4_000_000, flags=0x0202, **regs):
        """kind: 'near' (ret) or 'far' (retf); default by the name's suffix
        convention is NOT guessed - say it when it is far."""
        uc = self.uc
        kind = kind or "near"
        for r in ("ax", "bx", "cx", "dx", "si", "di", "bp"):
            uc.reg_write(REG[r], regs.get(r, 0xA5A5) & 0xFFFF)
        kd = self.kseg
        uc.reg_write(UC_X86_REG_DS, regs.get("ds", kd))
        uc.reg_write(UC_X86_REG_ES, regs.get("es", kd))
        uc.reg_write(UC_X86_REG_SS, self.lseg)
        sp = self.off("sch_stacks") + 0x800
        uc.reg_write(UC_X86_REG_SP, sp)
        uc.reg_write(UC_X86_REG_EFLAGS, flags)
        seg, off = self.seg(name), self.off(name)
        if kind == "far":
            self._push(self.hfar[0]); self._push(self.hfar[1])
        else:
            self._push(self.hcold if self.segname(name) == "COLD_SEG" else self.htext)
        uc.reg_write(UC_X86_REG_CS, seg)
        uc.reg_write(UC_X86_REG_IP, off)
        cnt = [0]

        def code(uc_, addr, size, ud):
            cnt[0] += 1
        h = uc.hook_add(UC_HOOK_CODE, code)
        try:
            uc.emu_start(seg * 16 + off, 0, count=limit)
        finally:
            uc.hook_del(h)
        self.icount = cnt[0]
        out = {r: uc.reg_read(REG[r]) for r in ("ax", "bx", "cx", "dx", "si", "di", "bp", "sp", "ds", "es", "ss", "cs", "ip")}
        fl = uc.reg_read(UC_X86_REG_EFLAGS)
        out["fl"] = fl & 0xFFFF
        out["cf"] = fl & 1
        out["zf"] = (fl >> 6) & 1
        out["if"] = (fl >> 9) & 1
        out["df"] = (fl >> 10) & 1
        out["n"] = cnt[0]
        # where did it stop?
        stop = (out["cs"], (out["ip"] - 1) & 0xFFFF)
        want = self.hfar if kind == "far" else (seg, self.hcold if self.segname(name) == "COLD_SEG" else self.htext)
        out["ok"] = (stop == want) and cnt[0] < limit
        out["spd"] = out["sp"] - sp      # 0 = balanced
        return out
