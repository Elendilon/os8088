#!/usr/bin/env python3
"""uc.py - tiny unicorn helpers: span(arm_file_prefix, section, label) -> bytes; run(code, regs, mem) -> regs"""
import re, sys
from unicorn import *
from unicorn.x86_const import *
S = "/home/user/ksp25/scratch/boot"
def span(prefix, sec, lab, end=None):
    L = open(prefix + ".map").read().split("\n")
    for l in L:
        m = re.match(r'\s*([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]+)\s+\w+\s+(\.\S+)', l)
        if m and m.group(5) == sec: vstart, start, length = int(m.group(1), 16), int(m.group(2), 16), int(m.group(4), 16)
    idx = [i for i, l in enumerate(L) if l.startswith('---- Section %s ' % sec)]
    ss = []
    for l in L[idx[-1]+1:]:
        if l.startswith('---- Section'): break
        m = re.match(r'\s*([0-9A-F]+)\s+([0-9A-F]+)\s+(\S+)', l)
        if m: ss.append((int(m.group(2), 16), m.group(3)))
    d = dict((n, a) for a, n in ss)
    a0 = d[lab]
    top = sorted(a for a, n in ss if '.' not in n and a > a0)
    a1 = d[end] if end else (top[0] if top else vstart + length)
    return a0, open(prefix + ".bin", "rb").read()[start + a0 - vstart: start + a1 - vstart]
REG = dict(ax=UC_X86_REG_AX, bx=UC_X86_REG_BX, cx=UC_X86_REG_CX, dx=UC_X86_REG_DX, si=UC_X86_REG_SI, di=UC_X86_REG_DI,
           bp=UC_X86_REG_BP, sp=UC_X86_REG_SP, ds=UC_X86_REG_DS, es=UC_X86_REG_ES, ss=UC_X86_REG_SS, cs=UC_X86_REG_CS,
           flags=UC_X86_REG_EFLAGS, ip=UC_X86_REG_IP)
class M:
    def __init__(self):
        self.u = Uc(UC_ARCH_X86, UC_MODE_16)
        self.u.mem_map(0, 0x110000)
    def load(self, seg, off, data): self.u.mem_write(seg * 16 + off, bytes(data))
    def rd(self, seg, off, n): return bytes(self.u.mem_read(seg * 16 + off, n))
    def call(self, seg, off, regs, far=False, maxins=200000):
        u = self.u
        for k, v in regs.items(): u.reg_write(REG[k], v)
        ss = regs.get("ss", 0x9000); sp = regs.get("sp", 0xFF00)
        u.reg_write(REG["ss"], ss)
        # return address -> a HLT stub at F000:FFF0
        self.load(0xF000, 0xFFF0, b"\xF4")
        if far:
            sp -= 4; u.mem_write(ss * 16 + sp, (0xFFF0).to_bytes(2, "little") + (0xF000).to_bytes(2, "little"))
        else:
            sp -= 2; u.mem_write(ss * 16 + sp, (0xFFF0).to_bytes(2, "little"))
            self.load(seg, 0xFFF0, b"\xF4")
        u.reg_write(REG["sp"], sp); u.reg_write(REG["cs"], seg)
        try:
            u.emu_start(seg * 16 + off, 0x10FFFF, count=maxins)
        except UcError as e:
            pass
        return {k: u.reg_read(v) for k, v in REG.items()}
