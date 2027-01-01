"""dh.py - a DIFFERENTIAL driver over kh.py: the same routine, the same inputs,
on a BASE kernel's own bytes and on a NEW one's (kernel size pass 25, the
harness agent).

    p = Pair("/tmp/h/base-big", "/tmp/h/new-big")
    p.each(lambda k: k.sw("vid_cw", 640))           # state, by NAME on each
    a, b = p.call("sw_fill", ax=3, bx=4, cx=99, dx=7)   # two result dicts
    p.cost                                          # clocks, (base, new)

Cost is the brief's model, `max(clocks, 4 x bytes)` per instruction on an 8088
(the 8086 manual's clocks, plus 4 per word moved): good for a DIFFERENCE
between two spellings of one routine, and nobody's absolute time.

`plant(k, name, old, new, nth=0)` rewrites bytes inside routine `name` of one
loaded kernel: the planted breaks.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kh import *
import capstone
from capstone.x86 import X86_OP_MEM, X86_OP_REG, X86_OP_IMM

_MD = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_16)
_MD.detail = True
_SH = ("shl", "shr", "sar", "rol", "ror", "rcl", "rcr", "sal")


def ea(ins, op):
    m = op.mem
    b, i, d = m.base, m.index, m.disp
    c = 5 if (b or i) else 6
    if b and i: c = 7
    if d and (b or i): c += 4
    if any(p in (0x26, 0x2E, 0x36, 0x3E) for p in ins.prefix): c += 2
    return c


def clocks(ins, cx, cl, taken):
    """8088 clocks for one instruction; `taken` for a branch, cx for a rep"""
    m = ins.mnemonic
    rep = m.startswith("rep")
    base = m.split()[-1]
    ops = ins.operands
    mem = next((o for o in ops if o.type == X86_OP_MEM), None)
    w = 4 if (mem is not None and mem.size == 2) else 0
    if base.startswith(("movs", "stos", "lods", "scas", "cmps")) and len(base) == 5:
        per = {"movs": 17, "stos": 10, "lods": 13, "scas": 15, "cmps": 22}[base[:4]]
        one = {"movs": 18, "stos": 11, "lods": 12, "scas": 15, "cmps": 22}[base[:4]]
        x = (8 if base[:4] in ("movs", "cmps") else 4) if base.endswith("w") else 0
        sg = 2 if any(p in (0x26, 0x2E, 0x36, 0x3E) for p in ins.prefix) else 0
        return (9 + cx * (per + x) + sg) if rep else one + x + sg
    if m in ("jmp", "ljmp"):
        return 15 if ops and ops[0].type == X86_OP_IMM else 18 + (ea(ins, mem) + w if mem else 0)
    if m in ("loop", "loope", "loopne"): return 17 if taken else 5
    if m == "jcxz": return 18 if taken else 6
    if m[0] == "j": return 16 if taken else 4
    if m == "call": return 23 if mem is None else 21 + ea(ins, mem) + 8
    if m == "lcall": return 36 if mem is None else 53 + ea(ins, mem)
    if m == "ret": return 20 if not ops else 24
    if m in ("retf", "lret"): return 34
    if m == "iret": return 44
    if m == "int": return 71
    if m == "push": return (24 + ea(ins, mem)) if mem else (14 if "s" in ins.op_str and ins.op_str[-1] == "s" else 15)
    if m == "pop": return (25 + ea(ins, mem)) if mem else 12
    if m in ("pushf", "pushfd"): return 14
    if m in ("popf", "popfd"): return 12
    if m == "xlatb": return 11 + (2 if ins.prefix[1] else 0)
    if m in ("cbw", "clc", "stc", "cli", "sti", "cld", "std", "cmc", "hlt"): return 2
    if m == "cwd": return 5
    if m in ("lahf", "sahf"): return 4
    if m == "nop": return 3
    if m == "xchg":
        if mem: return 17 + ea(ins, mem) + 2 * w
        return 3 if ins.size == 1 else 4
    if m == "lea": return 2 + ea(ins, mem)
    if m in ("les", "lds"): return 24 + ea(ins, mem)
    if m in _SH:
        by = len(ops) > 1 and ops[1].type == X86_OP_REG
        if mem: return (20 + 4 * cl if by else 15) + ea(ins, mem) + 2 * w
        return 8 + 4 * cl if by else 2
    if m in ("mul", "imul"): return 77 if ops[0].size == 1 else 133 + w
    if m in ("div", "idiv"): return 90 if ops[0].size == 1 else 162 + w
    if m in ("inc", "dec", "not", "neg"):
        if mem: return 15 + ea(ins, mem) + 2 * w
        return 3
    if m in ("in", "out"): return 12
    if m == "mov":
        if mem is None: return 4 if ops[1].type == X86_OP_IMM else 2
        if ins.opcode[0] in (0xA0, 0xA1, 0xA2, 0xA3): return 10 + w
        if ops[0].type == X86_OP_MEM:
            return (10 if ops[1].type == X86_OP_IMM else 9) + ea(ins, mem) + w
        return 8 + ea(ins, mem) + w
    if m in ("add", "sub", "and", "or", "xor", "adc", "sbb", "cmp", "test"):
        imm = ops[1].type == X86_OP_IMM
        if mem is None:
            return (4 if imm else 3)
        if m == "cmp": return (10 if imm else 9) + ea(ins, mem) + w
        if m == "test": return (11 if imm else 9) + ea(ins, mem) + w
        if ops[0].type == X86_OP_MEM: return (17 if imm else 16) + ea(ins, mem) + 2 * w
        return 9 + ea(ins, mem) + w
    raise KeyError("no clocks for %s %s" % (m, ins.op_str))


def clocks286(ins, cx, cl, taken):
    """286 clocks in PROTECTED MODE, off the 80286 manual's tables (no wait
    states, a word at an odd address not charged): kern_mega's own path"""
    m = ins.mnemonic; ops = ins.operands; o = [x.type for x in ops]
    mem = X86_OP_MEM in o
    segs = ("ds", "es", "ss", "cs")
    sreg = [i for i, x in enumerate(ops) if x.type == X86_OP_REG and ins.reg_name(x.reg) in segs]
    if m.startswith("rep"): return 5 + 4 * cx
    if m == "push": return 5 if mem else 3
    if m == "pop": return 20 if sreg else 5
    if m == "mov":
        if sreg and sreg[0] == 0: return 19 if mem else 17
        if not mem: return 2
        return 3 if o[0] == X86_OP_MEM else 5
    if m[0] == "j" and m not in ("jmp", "jcxz"): return 9 if taken else 3
    t = {"pusha": 17, "pushaw": 17, "popa": 19, "popaw": 19, "pushf": 3, "popf": 5, "jmp": 9, "ljmp": 25, "call": 11 if mem else 9, "lcall": 28, "ret": 13, "retf": 27,
         "iret": 33, "cli": 3, "sti": 2, "nop": 3, "clc": 2, "stc": 2, "cmc": 2, "cld": 2, "cbw": 2, "cwde": 2, "cwd": 2, "cdq": 2, "in": 5, "out": 3, "les": 21, "lds": 21, "lgdt": 11, "lidt": 12,
         "smsw": 2, "lmsw": 3, "lldt": 17, "xchg": 5 if mem else 3, "mul": 24 if mem else 21, "int": 40, "int3": 40, "hlt": 2, "jcxz": 10 if taken else 4, "loop": 10 if taken else 4,
         "loopne": 10 if taken else 4, "lea": 3, "xlatb": 5, "lahf": 2, "sahf": 2}
    if m in t: return t[m]
    if m in _SH:
        n = 1 if len(ops) < 2 or o[1] == X86_OP_IMM and ops[1].imm == 1 else ops[1].imm if o[1] == X86_OP_IMM else cl
        return (7 if mem else 2) if n == 1 and (len(ops) < 2 or o[1] == X86_OP_IMM) else (8 if mem else 5) + n
    if m in ("inc", "dec", "not", "neg"): return 7 if mem else 2
    if m in ("add", "sub", "and", "or", "xor", "adc", "sbb", "cmp", "test"):
        if mem: return 6 if m in ("cmp", "test") else 7
        return 3 if o[1] == X86_OP_IMM else 2
    if m in ("stosw", "stosb"): return 3
    if m in ("lodsw", "lodsb", "movsw", "movsb"): return 5
    raise KeyError("no 286 clocks for %s %s" % (m, ins.op_str))


class DK(K):
    """kh.K with a cost meter and named stubs."""
    def __init__(self, prefix):
        super().__init__(prefix)
        self._ic = {}
        self.cost = 0
        self.meter = False
        self._prev = None
        self.trace = None
        self.price = lambda ins, cx, cl, taken: max(clocks(ins, cx, cl, taken), 4 * ins.size)

    def _cost_hook(self, uc, addr, size, ud):
        p = self._prev
        if p is not None:
            ins, a, cx, cl = p
            taken = addr != a + ins.size
            self.cost += self.price(ins, cx, cl, taken)
            self._prev = None
        ins = self._ic.get(addr)
        if ins is None:
            ins = next(_MD.disasm(bytes(uc.mem_read(addr, 15)), 0))
            self._ic[addr] = ins
        if p is not None and p[1] == addr and ins.mnemonic.startswith("rep"):
            self.cost -= self.price(p[0], p[2], p[3], False)
            self._prev = p              # a rep is hooked once an element
            return
        cx = uc.reg_read(UC_X86_REG_CX)
        self._prev = (ins, addr, cx, cx & 0xFF)

    def run(self, name, **kw):
        h = None
        self.cost = 0
        self._prev = None
        if self.meter:
            h = self.uc.hook_add(UC_HOOK_CODE, self._cost_hook)
        try:
            r = self.call(name, **kw)
        finally:
            if h is not None: self.uc.hook_del(h)
        r["cost"] = self.cost
        return r

    def span(self, name):
        """(linear start, length to the next global label in its section)"""
        sec, off = self.sym[name]
        nxt = min((o for n, (s, o) in self.sym.items() if s == sec and o > off and "." not in n),
                  default=self.sec[sec]["vstart"] + self.sec[sec]["length"])
        return self.lin(name), nxt - off

    def plant(self, name, old, new, nth=0):
        a, n = self.span(name)
        body = self.rb(a, n)
        at = -1
        for _ in range(nth + 1):
            at = body.find(old, at + 1)
            assert at >= 0, "plant: %s has no %s" % (name, old.hex())
        assert len(old) == len(new)
        self.uc.mem_write(a + at, new)
        self.uc.ctl_remove_cache(a + at, a + at + len(new))
        self._ic.clear()


class Pair:
    def __init__(self, base, new, meter=False):
        self.b, self.n = DK(base), DK(new)
        self.b.meter = self.n.meter = meter
        self.cost = [0, 0]

    def each(self, f):
        f(self.b); f(self.n)

    def call(self, name, **kw):
        a, b = self.b.run(name, **kw), self.n.run(name, **kw)
        self.cost[0] += a["cost"]; self.cost[1] += b["cost"]
        return a, b
